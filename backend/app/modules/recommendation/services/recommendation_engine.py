from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.modules.progress_engine.models.progress import (
    TopicProgress
)

from app.modules.curriculum.models.curriculum import (
    Topic
)
from datetime import date
from app.modules.recommendation.models.recommendation_snapshot import (
    RecommendationSnapshot
)


from app.modules.study.models.study_session import (
    StudySession
)


class RecommendationEngine:


    @staticmethod
    def calculate_exam_metrics(progresses):

        total_topics = len(progresses)

        completed_topics = len([
            p for p in progresses
            if (
                (p.mastery_score or 0) >= 75 and
                p.total_questions >= 20
            )
        ])

        remaining_topics = (
            total_topics - completed_topics
        )

        return {
            "total_topics": total_topics,
            "completed_topics": completed_topics,
            "remaining_topics": remaining_topics
        }

   

    @staticmethod
    def calculate_priority(
        progress,
        temporal_pressure=1
    ):
        accuracy_rate = 0

        if (
            progress.total_questions and
            progress.total_questions > 0
        ):

            accuracy_rate = (

                progress.total_correct /
                progress.total_questions

            )

        weakness_score = (
            1 - accuracy_rate
        )

        retention_risk = 0

        if progress.next_review_at:

            now = datetime.now(
                timezone.utc
            )

            if progress.next_review_at < now:

                days_overdue = (

                    now -
                    progress.next_review_at

                ).days

                retention_risk = min(
                    days_overdue * 0.1,
                    1
                )

        backlog_score = min(

            (
                progress.backlog_score or 0
            ) / 100,

            1

        )

        recency_penalty = 0

        if progress.last_studied_at:

            days = (

                datetime.now(
                    timezone.utc
                )

                - progress.last_studied_at

            ).days

            if days <= 1:
                recency_penalty = -0.5

        topic_weight = 1
        subject_weight = 1
        frequency_weight = 1
        roi_score = 1
        difficulty_score = 1

        if progress.topic:

            topic_weight = (
                progress.topic.weight or 1
            )

            frequency_weight = (
                progress.topic.frequency_weight or 1
            )

            roi_score = (
                progress.topic.roi_score or 1
            )

            difficulty_score = max(

                (
                    progress.topic.difficulty_score
                    or 1
                ),

                0.1

            )

            if progress.topic.subject:

                subject_weight = (
                    progress.topic.subject.weight or 1
                )

        strategic_priority = (

            subject_weight * 0.35 +

            topic_weight * 0.25 +

            frequency_weight * 0.20 +

            roi_score * 0.15 +

            (1 / difficulty_score) * 0.05

        )

        base_score = (

            strategic_priority * 0.30 +

            weakness_score * 0.15 +

            retention_risk * 0.30 +

            backlog_score * 0.25

        )

        final_score = (
            base_score *
            temporal_pressure
        )

        final_score += (
            recency_penalty * 0.05
        )
        
        # =========================
        # MASTERED DECAY
        # =========================

        if (
            (progress.mastery_score or 0) >= 75
            and
            (progress.total_questions or 0) >= 20
        ):
            final_score *= 0.90

        return round(
            final_score,
            2
        )

    @staticmethod
    def generate_reason(progress):

        reasons = []

        if (
            progress.total_questions or 0
        ) == 0:

            return [
                "Tópico não estudado"
            ]

        if (
            progress.next_review_at and
            progress.next_review_at <
            datetime.now(timezone.utc)
        ):

            reasons.append(
                "Revisão vencida"
            )

        if (
            (progress.mastery_score or 0)
            < 50
        ):

            reasons.append(
                "Baixo domínio"
            )

        if (
            (progress.backlog_score or 0)
            > 10
        ):

            reasons.append(
                "Backlog acumulado"
            )

        if not reasons:

            reasons.append(
                "Manutenção de progresso"
            )

        if (
            progress.retention_score or 0
        ) < 40:

            reasons.append(
                "Risco de esquecimento"
            )

        if (
            progress.total_questions or 0
        ) == 0:

            reasons.append(
                "Tópico não estudado"
            )


        return reasons

    @staticmethod
    def calculate_temporal_pressure(
        exam_date
    ):

        if not exam_date:
            return 1

        remaining_days = (
            exam_date - date.today()
        ).days

        if remaining_days <= 15:
            return 3.0

        if remaining_days <= 30:
            return 2.3

        if remaining_days <= 60:
            return 1.8

        if remaining_days <= 120:
            return 1.4

        return 1

    @staticmethod
    def calculate_pacing_metrics(
        progresses,
        exam_date
    ):

        total_topics = len(progresses)

        completed_topics = len([

            p for p in progresses

            if (
                (p.mastery_score or 0) >= 75
                and
                (p.total_questions or 0) >= 20
            )

        ])

        remaining_topics = (
            total_topics - completed_topics
        )

        if not exam_date:

            return {

                "total_topics":
                    total_topics,

                "completed_topics":
                    completed_topics,

                "remaining_topics":
                    remaining_topics,

                "remaining_days":
                    None,

                "required_daily_topics":
                    None,

                "required_weekly_topics":
                    None,

                "completion_percentage":
                    round(
                        (
                            completed_topics /
                            total_topics
                        ) * 100,
                        1
                    ) if total_topics else 0
            }

        remaining_days = max(
            (
                exam_date - date.today()
            ).days,
            1
        )

        required_daily_topics = round(

            (
                remaining_topics * 2.5
            ) / remaining_days,

            2
        )

        required_weekly_topics = round(
            required_daily_topics * 7,
            1
        )

        completion_percentage = round(
            (
                completed_topics /
                total_topics
            ) * 100,
            1
        ) if total_topics else 0

        return {

            "total_topics":
                total_topics,

            "completed_topics":
                completed_topics,

            "remaining_topics":
                remaining_topics,

            "remaining_days":
                remaining_days,

            "required_daily_topics":
                required_daily_topics,

            "required_weekly_topics":
                required_weekly_topics,

            "completion_percentage":
                completion_percentage

        }

    @staticmethod
    def calculate_velocity_metrics(
        progresses,
        exam_date
    ):

        total_topics = len(progresses)

        completed_topics = len([

            p for p in progresses

            if (
                (p.mastery_score or 0) >= 75
                and
                (p.total_questions or 0) >= 20
            )

        ])

        total_questions = sum([

            (p.total_questions or 0)

            for p in progresses

        ])

        # =========================
        # CURRENT VELOCITY
        # =========================

        recent_mastered = len([

            p for p in progresses

            if (

                (p.mastery_score or 0) >= 60

                and

                p.last_studied_at

                and

                (
                    datetime.now(timezone.utc)
                    - p.last_studied_at
                ).days <= 14

            )

        ])

        current_daily_velocity = round(
            recent_mastered / 14,
            2
        )

        remaining_topics = (
            total_topics - completed_topics
        )

        # =========================
        # PROJECTION
        # =========================

        if current_daily_velocity <= 0:

            projected_completion_days = None

        else:

            projected_completion_days = round(
                remaining_topics /
                current_daily_velocity
            )

        # =========================
        # TRACK STATUS
        # =========================

        is_on_track = True

        delay_risk = "LOW"

        if exam_date:

            remaining_days = max(
                (
                    exam_date - date.today()
                ).days,
                1
            )

            if (
                projected_completion_days
                and
                projected_completion_days > remaining_days
            ):

                is_on_track = False

                delay_ratio = (
                    projected_completion_days /
                    remaining_days
                )

                if delay_ratio >= 2:
                    delay_risk = "HIGH"

                elif delay_ratio >= 1.3:
                    delay_risk = "MEDIUM"

                else:
                    delay_risk = "LOW"

        return {

            "current_daily_velocity":
                current_daily_velocity,

            "projected_completion_days":
                projected_completion_days,

            "is_on_track":
                is_on_track,

            "delay_risk":
                delay_risk

        }
    
    @staticmethod
    def normalize_reason(reason):

        if isinstance(reason, list):

            return " • ".join(reason)

        return reason or ""

    @staticmethod
    def determine_task_type(item):

        mastery = (
            item.get("mastery_score", 0)
        )

        retention = (
            item.get("retention_score", 0)
        )

        total_questions = (
            item.get("total_questions", 0)
        )

        next_review_at = item.get(
            "next_review_at"
        )

        now = datetime.now(timezone.utc)

        # =========================
        # NEVER STUDIED
        # =========================

        if total_questions == 0:
            return "study"

        # =========================
        # REVIEW DUE
        # =========================

        if (
            next_review_at
            and
            next_review_at <= now
        ):
            return "review"

        # =========================
        # LOW RETENTION
        # =========================

        if retention < 60:
            return "review"

        # =========================
        # LOW MASTERY
        # =========================

        if mastery < 75:
            return "practice"

        # =========================
        # MASTERED
        # =========================

        return "practice"

    @staticmethod
    def generate_daily_workload(

        reviews,
        focus,
        learning,
        new_topics,
        exam_metrics,
        velocity_metrics,
        coverage_metrics

    ):

        required_daily_topics = max(
            1,
            int(
                exam_metrics.get(
                    "required_daily_topics",
                    1
                )
            )
        )

        coverage_rate = (
            coverage_metrics.get(
                "coverage_rate",
                0
            )
        )

        early_stage = (
            coverage_rate < 20
        )

        delay_risk = (
            velocity_metrics.get(
                "delay_risk",
                "LOW"
            )
        )
        
        # =========================
        # PRESSURE
        # =========================

        if required_daily_topics >= 6:
            mission_type = "critical"

        elif required_daily_topics >= 3:
            mission_type = "high"

        else:
            mission_type = "normal"

        # =========================
        # DYNAMIC COUNTS
        # =========================
        overdue_reviews = len(reviews)

        review_count = min(

            max(
                0,
                overdue_reviews
            ),

            10

        )

        study_count = min(

            max(
                4,
                int(required_daily_topics * 1.8)
            ),

            15
        )

        practice_count = min(

            max(
                3,
                required_daily_topics
            ),

            8
        )

        if coverage_rate < 30:

            new_topic_count = 3

        elif coverage_rate < 50:

            new_topic_count = 2

        else:

            new_topic_count = 1

        tasks = []

        max_questions_budget = (
            80 if early_stage else 120
        )

        if delay_risk == "HIGH":

            study_count += 2

            practice_count += 1

            max_questions_budget += 15

            mission_type = "critical"

        current_questions = 0

        # =========================
        # REVIEWS
        # =========================
        used_topics = set()
        for item in reviews[:review_count]:

            topic_key = item["topic_id"]

            if topic_key in used_topics:
                continue
        
            if current_questions + 10 > max_questions_budget:
                break
           
            tasks.append({

                "type": "review",

                "priority": "high",

                "strategic_priority":
                    item.get(
                        "strategic_priority",
                        0
                    ),

                "subject":
                    item["subject_name"],

                "topic":
                    item["topic_name"],

                "questions": 10,

                "reason":
                    RecommendationEngine.normalize_reason(
                        item["reason"]
                    )

            })
            used_topics.add(topic_key)
            current_questions += 10

        # =========================
        # STUDY
        # =========================

        for item in focus[:study_count]:

            topic_key = item["topic_id"]

            if topic_key in used_topics:
                continue

            if current_questions + 20 > max_questions_budget:
                break

            tasks.append({

                "type":
                    RecommendationEngine
                    .determine_task_type(
                        item
                    ),

                "priority": "high",

                "strategic_priority":
                    item.get(
                        "strategic_priority",
                        0
                    ),

                "subject":
                    item["subject_name"],

                "topic":
                    item["topic_name"],

                "questions": 20,

                "reason":
                    RecommendationEngine.normalize_reason(
                        item["reason"]
                    )

            })
            used_topics.add(topic_key)
            current_questions += 20

        # =========================
        # PRACTICE
        # =========================

        for item in learning[:practice_count]:

            topic_key = item["topic_id"]

            if topic_key in used_topics:
                continue

            if current_questions + 15 > max_questions_budget:
                break

            tasks.append({

                "type":
                    RecommendationEngine
                    .determine_task_type(
                        item
                    ),

                "priority": "medium",

                "strategic_priority":

                    item.get(
                        "strategic_priority",
                        0
                    ),

                "subject":
                    item["subject_name"],

                "topic":
                    item["topic_name"],

                "questions": 15,

                "reason":
                    RecommendationEngine.normalize_reason(
                        "Fixação e evolução"
                    )

            })
            used_topics.add(topic_key)
            current_questions += 15

        # =========================
        # NEW TOPICS
        # =========================

        for item in new_topics[:new_topic_count]:
            topic_key = item["topic_id"]

            if topic_key in used_topics:
                continue

            if current_questions + 10 > max_questions_budget:
                break

            tasks.append({

                "type": "new_topic",

                "priority": "medium",

                "strategic_priority":

                    item.get(
                        "strategic_priority",
                        0
                    ),

                "protected": True,

                "subject":
                    item["subject_name"],

                "topic":
                    item["topic_name"],

                "questions": 10,

                "reason":
                    RecommendationEngine.normalize_reason(
                        "Expandir cobertura do edital"
                    )

            })
            used_topics.add(topic_key)
            current_questions += 10

        required_questions = sum(
            task["questions"]
            for task in tasks
        )

        estimated_hours = round(
            required_questions / 15,
            1
        )
        max_human_hours = 8

        preliminary_survival_mode = (
            estimated_hours > max_human_hours
        )
        if preliminary_survival_mode:

            review_count = min(
                review_count,
                5
            )

            study_count = min(
                study_count,
                6
            )

            practice_count = min(
                practice_count,
                4
            )

            if coverage_rate < 25:

                new_topic_count = 2

            else:

                new_topic_count = 1
        if preliminary_survival_mode:

            protected_tasks = [

                t for t in tasks

                if t.get("protected")

            ]

            normal_tasks = [

                t for t in tasks

                if not t.get("protected")

            ]

            normal_tasks = sorted(

                normal_tasks,

               key=lambda t: (

                    t.get(
                        "strategic_priority",
                        0
                    )

                    +

                    (
                        2
                        if t["type"] == "review"
                        else 0
                    )

                    +

                    (
                        1
                        if t["type"] == "practice"
                        else 0
                    )

                ),

                reverse=True

            )

            remaining_slots = max(
                0,
                12 - len(protected_tasks)
            )

            tasks = (
                protected_tasks +
                normal_tasks[:remaining_slots]
            )

            required_questions = sum(
                task["questions"]
                for task in tasks
            )

            estimated_hours = round(
                required_questions / 15,
                1
            )

        subject_counter = {}

        filtered_tasks = []

        for task in tasks:

            subject = task["subject"]

            current_count = (
                subject_counter.get(subject, 0)
            )


            if (

                current_count >= 3

                and

                task["type"] == "new_topic"

            ):
                continue

            filtered_tasks.append(task)

            subject_counter[subject] = (
                current_count + 1
            )

        tasks = filtered_tasks

        required_questions = sum(
            task["questions"]
            for task in tasks
        )

        estimated_hours = round(
            required_questions / 15,
            1
        )

        survival_mode = (
            estimated_hours > max_human_hours
        )

        planned_topics = len(tasks)
        
        return {

            "mission_type":
                mission_type,

            "pressure_level":
                delay_risk.lower(),

            "required_topics":
               planned_topics,

            "required_questions":
                required_questions,

            "estimated_hours":
                estimated_hours,

            "tasks":
                tasks,

            "survival_mode":
                survival_mode,

        }

    @staticmethod
    def reconcile_daily_tasks(

        db,
        tasks,
        study_sessions

    ):

        completed_count = 0

        skipped_count = 0

        topics_map = {

            topic.name: topic

            for topic in db.query(Topic).all()

        }

        for task in tasks:

            topic = topics_map.get(
                task.topic_name
            )

            if not topic:
                continue

            progress = topic.progress
            
            if task.auto_completed:
                continue
                
            completed = False

            # =========================
            # CHECK REAL EXECUTION
            # =========================

            for session in study_sessions:

                if (

                    session.topic_id == topic.id

                    and

                    session.created_at

                    and

                    session.created_at.date()
                    ==
                    datetime.now(timezone.utc).date()

                ):

                    completed = True
                    break

            # =========================
            # COMPLETED TASK
            # =========================

            if completed:

                task.auto_completed = True

                completed_count += 1

                if progress:

                    current_backlog = (
                        progress.backlog_score or 0
                    )

                    progress.backlog_score = max(
                        current_backlog - 15,
                        0
                    )

            # =========================
            # SKIPPED TASK
            # =========================

            else:

                if not progress:

                    progress = TopicProgress(

                        user_id=task.user_id,

                        topic_id=topic.id,

                        backlog_score=15,

                        mastery_score=0,

                        retention_score=0,

                        total_questions=0,

                        total_correct=0

                    )

                    db.add(progress)

                else:

                    current_backlog = (
                        progress.backlog_score or 0
                    )

                    progress.backlog_score = min(
                        current_backlog + 10,
                        100
                    )

                skipped_count += 1

                if progress:

                    current_backlog = (
                        progress.backlog_score or 0
                    )

                    progress.backlog_score = min(
                        current_backlog + 10,
                        100
                    )

        db.commit()

        # =========================
        # COMPLETION RATE
        # =========================

        completion_rate = 0

        if len(tasks) > 0:

            completion_rate = round(

                (
                    completed_count /
                    len(tasks)
                ) * 100,

                1

            )

        return {

            "completed_tasks":
                completed_count,

            "skipped_tasks":
                skipped_count,

            "completion_rate":
                completion_rate

        }
    
    @staticmethod
    def calculate_coverage_metrics(
        progresses
    ):

        total_topics = len(progresses)

        studied_topics = len([

            p for p in progresses

            if (

                (
                    p.total_questions or 0
                ) >= 10

                and

                (
                    p.mastery_score or 0
                ) >= 40

            )
        ])

        new_topics = (
            total_topics - studied_topics
        )

        coverage_rate = 0

        if total_topics > 0:

            coverage_rate = round(

                (
                    studied_topics /
                    total_topics
                ) * 100,

                1

            )

        return {

            "total_topics":
                total_topics,

            "studied_topics":
                studied_topics,

            "new_topics":
                new_topics,

            "coverage_rate":
                coverage_rate

        }