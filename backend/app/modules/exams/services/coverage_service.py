from sqlalchemy.orm import Session
from datetime import date
from typing import Dict, List

from app.modules.exams.models.exam_profile import (
    ExamProfile,
    ExamTopic,
    ExamSubject,
    ExamRole,
)

from app.modules.progress_engine.models.progress import TopicProgress

class CoverageService:
    
    @staticmethod
    def calculate_exam_coverage(db: Session, exam_id: int) -> Dict:
        """
        Calculates multidimensional coverage and competitive risk.
        """
        exam = db.get(ExamProfile, exam_id)

        exam_topics = (

            db.query(ExamTopic)

            .join(
                ExamRole,
                ExamTopic.role_id
                == ExamRole.id
            )

            .filter(
                ExamRole.exam_id == exam_id
            )

            .all()
        )
        
        if not exam_topics:
            return {"total_coverage_pct": 0, "risk_level": "unknown"}

        topic_ids = [et.topic_id for et in exam_topics]
        progress_records = db.query(TopicProgress).filter(
            TopicProgress.topic_id.in_(topic_ids)
        ).all()
        
        progress_map = {p.topic_id: p for p in progress_records}
        
        # 1. Base Metrics
        total_topics = len(exam_topics)
        studied_count = 0
        relevant_total = 0
        relevant_studied = 0
        strategic_points_total = 0
        strategic_points_earned = 0
        
        blind_spots = []
        
        for et in exam_topics:
            prog = progress_map.get(et.topic_id)
            is_studied = prog is not None and (prog.total_questions or 0) > 0
            
            if is_studied:
                studied_count += 1
            
            if (et.importance_weight or 0) > 1.5:
                relevant_total += 1
                if is_studied:
                    relevant_studied += 1
                mastery = (prog.mastery_score or 0) if prog else 0

                if (not is_studied) or (mastery < 50):
                    blind_spots.append({
                        "name": et.topic.name[:30] if et.topic else "Desconhecido",
                        "importance": et.importance_weight
                    })
            
            weight = (et.importance_weight or 1.0) * (et.frequency_weight or 1.0)
            strategic_points_total += weight
            if is_studied:
                strategic_points_earned += weight * ((prog.mastery_score or 0) / 100)

        # 2. Risk Assessment & Bottlenecks
        days_left = (exam.exam_date - date.today()).days if exam and exam.exam_date else 120
        topics_remaining = total_topics - studied_count
        
        req_velocity = topics_remaining / max(days_left, 1)
        
        # Readiness Calculation
        # Readiness = (Earned Strategic Points / Total Strategic Points) * 100
        readiness_score = round((strategic_points_earned / strategic_points_total) * 100, 1) if strategic_points_total else 0
        
        # Bottleneck detection by subject
        subject_risks = {}
        # Fetch ExamSubjects to know their weights
        exam_subjects = (

            db.query(ExamSubject)

            .join(
                ExamRole,
                ExamSubject.role_id
                == ExamRole.id
            )

            .filter(
                ExamRole.exam_id == exam_id
            )

            .all()
        )
        for es in exam_subjects:
            subject_risks[es.subject_id] = {
                "name": es.subject.name if es.subject else "Geral",
                "weight": es.importance_weight,
                "earned": 0,
                "total": 0
            }
            
        for et in exam_topics:
            weight = (et.importance_weight or 1.0) * (et.frequency_weight or 1.0)
            subj_id = et.topic.subject_id if et.topic else 0
            if subj_id in subject_risks:
                subject_risks[subj_id]["total"] += weight
                prog = progress_map.get(et.topic_id)
                if prog and (prog.total_questions or 0) > 0:
                    subject_risks[subj_id]["earned"] += weight * ((prog.mastery_score or 0) / 100)

        bottlenecks = []
        for s_id, data in subject_risks.items():
            mastery_pct = (data["earned"] / data["total"] * 100) if data["total"] > 0 else 100
            # A bottleneck is High Weight + Low Mastery (< 60%)
            if data["weight"] >= 1.2 and mastery_pct < 60:
                bottlenecks.append({
                    "subject": data["name"],
                    "mastery": round(mastery_pct, 1),
                    "priority": data["weight"]
                })

        return {
            "total_coverage_pct": round((studied_count / total_topics) * 100, 1) if total_topics else 0,
            "relevant_coverage_pct": round((relevant_studied / relevant_total) * 100, 1) if relevant_total else 0,
            "strategic_mastery_pct": round((strategic_points_earned / strategic_points_total) * 100, 1) if strategic_points_total else 0,
            "readiness_score": readiness_score,
            "risk_level": "critical" if readiness_score < 30 and days_left < 60 else "low",
            "req_velocity": round(req_velocity, 2),
            "blind_spots_count": len(blind_spots),
            "top_blind_spots": sorted(blind_spots, key=lambda x: x["importance"], reverse=True)[:3],
            "bottlenecks": sorted(bottlenecks, key=lambda x: x["priority"], reverse=True)[:2]
        }



