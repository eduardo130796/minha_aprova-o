from datetime import timedelta
from typing import Dict, List

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.modules.study.models.study_session import (
    StudySession,
)

from app.modules.recommendation.models.learning_profile import (
    LearningProfile,
)


class LearningProfileService:

    # =========================================================
    # PROFILE ACCESS
    # =========================================================

    @staticmethod
    def get_or_create_profile(
        db: Session,
    ) -> LearningProfile:
        """
        Retrieves or initializes the student's
        behavioral learning profile.
        """

        profile = (
            db.query(LearningProfile)
            .first()
        )

        if profile:
            return profile

        profile = LearningProfile(

            fatigue_threshold=90,

            practice_efficiency=1.0,

            absorption_velocity=1.0,
        )

        db.add(profile)

        db.commit()

        db.refresh(profile)

        return profile

    # =========================================================
    # FATIGUE ANALYSIS
    # =========================================================

    @staticmethod
    def analyze_fatigue(
        db: Session,
    ) -> int:
        """
        Estimates cognitive fatigue threshold
        based on performance decay over session duration.
        """

        sessions = (
            db.query(StudySession)
            .filter(
                StudySession.duration_minutes.isnot(None),

                StudySession.duration_minutes > 0,

                StudySession.total_questions > 0,
            )
            .order_by(
                StudySession.created_at.desc()
            )
            .limit(30)
            .all()
        )

        # -----------------------------------------------------
        # NOT ENOUGH DATA
        # -----------------------------------------------------

        if len(sessions) < 10:
            return 90

        # -----------------------------------------------------
        # DURATION BUCKETS
        # -----------------------------------------------------

        buckets = {
            30: [],
            60: [],
            90: [],
            120: [],
        }

        for session in sessions:

            try:

                accuracy = (
                    (
                        session.correct_answers
                        / session.total_questions
                    ) * 100
                )

            except Exception:
                accuracy = 0

            duration = (
                session.duration_minutes or 0
            )

            for limit in sorted(
                buckets.keys()
            ):

                if duration <= limit:
                    buckets[limit].append(
                        accuracy
                    )
                    break

        # -----------------------------------------------------
        # AVERAGE ACCURACY PER BUCKET
        # -----------------------------------------------------

        avg_accuracies = {}

        for limit, scores in buckets.items():

            if not scores:
                continue

            avg_accuracies[limit] = (
                sum(scores) / len(scores)
            )

        # -----------------------------------------------------
        # DROP-OFF DETECTION
        # -----------------------------------------------------

        base_accuracy = (
            avg_accuracies.get(30, 70)
        )

        for limit, accuracy in sorted(
            avg_accuracies.items()
        ):

            if accuracy < (
                base_accuracy * 0.85
            ):

                return max(
                    30,
                    limit - 15,
                )

        return 90

    # =========================================================
    # PRACTICE EFFICIENCY
    # =========================================================

    @staticmethod
    def analyze_practice_efficiency(
        db: Session,
    ) -> float:
        """
        Compares effectiveness between:
        - theory
        - questions/practice

        Returns:
        >1.0 => practice more effective
        <1.0 => theory more effective
        """

        results = (
            db.query(
                StudySession.study_type,

                func.avg(
                    (
                        StudySession.correct_answers
                        * 1.0
                    )
                    / func.nullif(
                        StudySession.total_questions,
                        0,
                    )
                ).label("avg_acc"),
            )
            .filter(
                StudySession.total_questions > 0
            )
            .group_by(
                StudySession.study_type
            )
            .all()
        )

        theory_acc = 0.0
        practice_acc = 0.0

        for row in results:

            avg_acc = float(
                row.avg_acc or 0
            )

            if row.study_type == "theory":
                theory_acc = avg_acc

            elif row.study_type in [
                "questions",
                "practice",
            ]:
                practice_acc = avg_acc

        # -----------------------------------------------------
        # SAFE COMPARISON
        # -----------------------------------------------------

        if theory_acc <= 0:
            return 1.0

        if practice_acc <= 0:
            return 1.0

        efficiency = (
            practice_acc / theory_acc
        )

        return round(
            max(0.5, min(efficiency, 2.0)),
            2,
        )

    # =========================================================
    # PROFILE REFRESH
    # =========================================================

    @staticmethod
    def refresh_user_profile(
        db: Session,
    ) -> LearningProfile:
        """
        Refreshes longitudinal behavioral signals.

        Includes:
        - fatigue
        - practice efficiency
        - calibrated absorption velocity
        """

        from app.modules.recommendation.services.evaluation_service import (
            EvaluationService,
        )

        profile = (
            LearningProfileService
            .get_or_create_profile(
                db,
            )
        )

        # -----------------------------------------------------
        # CORE SIGNALS
        # -----------------------------------------------------

        try:

            profile.fatigue_threshold = (
                LearningProfileService
                .analyze_fatigue(
                    db,
                )
            )

        except Exception as e:

            print(
                "[LearningProfile] "
                f"Fatigue analysis error: {str(e)}"
            )

        try:

            profile.practice_efficiency = (
                LearningProfileService
                .analyze_practice_efficiency(
                    db,
                )
            )

        except Exception as e:

            print(
                "[LearningProfile] "
                f"Practice efficiency error: {str(e)}"
            )

        # -----------------------------------------------------
        # EXECUTION FEEDBACK
        # -----------------------------------------------------

        adherence = (
            EvaluationService
            .calculate_adherence(
                db,
                days=7,
            )
        )

        velocity_multiplier = (
            EvaluationService
            .validate_velocity(
                db,
                days=7,
            )
        )

        adherence_pct = adherence.get(
            "adherence_pct",
            100,
        )

        # -----------------------------------------------------
        # FATIGUE CALIBRATION
        # -----------------------------------------------------

        if adherence_pct < 50:

            profile.fatigue_threshold = max(
                30,

                int(
                    (
                        profile.fatigue_threshold
                        or 90
                    ) * 0.8
                ),
            )

        # -----------------------------------------------------
        # ABSORPTION VELOCITY
        # -----------------------------------------------------

        if velocity_multiplier > 0:

            profile.absorption_velocity = round(
                max(
                    0.3,
                    min(
                        1.0 / velocity_multiplier,
                        2.0,
                    ),
                ),
                2,
            )

        # -----------------------------------------------------
        # PERSIST
        # -----------------------------------------------------

        db.commit()

        db.refresh(profile)

        return profile