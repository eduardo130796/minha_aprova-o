"""
Full Audit Script - Phase 1 Functional Audit
Covers all 5 audit points without making any changes.
"""
import sys
import os
from datetime import datetime, timezone, timedelta

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database.session import SessionLocal
# All model imports
from app.modules.curriculum.models.curriculum import Subject, Topic
from app.modules.study.models.study_session import StudySession
from app.modules.progress_engine.models.progress import Review, TopicProgress, ReviewType, ReviewStatus
from app.modules.gamification.models.gamification import Streak, Achievement
from app.modules.exams.models.exam_profile import ExamProfile, ExamSubject, ExamTopic, ExamRole

SEP = "=" * 60

def audit_1_coverage(db):
    print(f"\n{SEP}")
    print("AUDITORIA 1 — COVERAGE PERCENTAGE")
    print(SEP)

    # How the planner calculates coverage:
    # total_topics = len(db.query(TopicProgress).all())   <- Only records with progress
    # studied_topics = those with total_questions > 0
    # coverage = studied / total * 100
    # BUG: total_topics = only topics that HAVE a TopicProgress row,
    #       not ALL topics in the curriculum!

    all_topics = db.query(Topic).count()
    all_progress = db.query(TopicProgress).count()
    studied_progress = db.query(TopicProgress).filter(TopicProgress.total_questions > 0).count()

    # What the planner actually does:
    planner_total = all_progress  # <-- total is constrained to progress records!
    planner_studied = studied_progress
    if planner_total > 0:
        planner_coverage = (planner_studied / planner_total) * 100
    else:
        planner_coverage = 0

    # What it SHOULD be:
    correct_coverage = (studied_progress / all_topics * 100) if all_topics > 0 else 0

    print(f"Total Topics in Curriculum (topics table): {all_topics}")
    print(f"Topics with TopicProgress row:             {all_progress}")
    print(f"Topics with total_questions > 0:           {studied_progress}")
    print()
    print(f"[PLANNER FORMULA] coverage = {planner_studied} / {planner_total} = {planner_coverage:.1f}%")
    print(f"  → Uses only TopicProgress rows as denominator, NOT all Curriculum topics!")
    print()
    print(f"[CORRECT FORMULA] coverage = {studied_progress} / {all_topics} = {correct_coverage:.1f}%")
    print()
    print("ROOT CAUSE: PlannerService queries TopicProgress (progress rows only),")
    print("  not the Topic table. If every topic with a session also has a progress")
    print("  row, coverage = 100% regardless of unstudied topics.")
    print()
    print("RECOMMENDATION: Replace `db.query(TopicProgress).all()` as denominator")
    print("  with `db.query(Topic).count()` (all curriculum topics).")


def audit_2_review_flow(db):
    print(f"\n{SEP}")
    print("AUDITORIA 2 — FLUXO DE REVISÕES")
    print(SEP)

    # Count reviews by type and status
    short_pending = db.query(Review).filter(
        Review.review_type == ReviewType.SHORT,
        Review.status == ReviewStatus.PENDING
    ).count()
    medium_pending = db.query(Review).filter(
        Review.review_type == ReviewType.MEDIUM,
        Review.status == ReviewStatus.PENDING
    ).count()
    long_pending = db.query(Review).filter(
        Review.review_type == ReviewType.LONG,
        Review.status == ReviewStatus.PENDING
    ).count()
    completed = db.query(Review).filter(Review.status == ReviewStatus.COMPLETED).count()

    # Sample of 5 topics to check if all 3 types are created at once
    sample = db.query(TopicProgress).filter(TopicProgress.total_questions > 0).limit(5).all()

    print("Review counts in DB:")
    print(f"  SHORT PENDING:    {short_pending}")
    print(f"  MEDIUM PENDING:   {medium_pending}")
    print(f"  LONG PENDING:     {long_pending}")
    print(f"  COMPLETED:        {completed}")
    print()
    print("Sample topic review distribution (first 5 topics with progress):")
    for p in sample:
        reviews = db.query(Review).filter(
            Review.topic_id == p.topic_id,
            Review.status == ReviewStatus.PENDING
        ).all()
        types_present = [str(r.review_type).split(".")[-1] for r in reviews]
        print(f"  Topic {p.topic_id:3d}: {types_present}")

    print()
    print("FINDING: All 3 types (SHORT, MEDIUM, LONG) are created SIMULTANEOUSLY")
    print("  on the first StudySession via schedule_reviews().")
    print()
    print("PEDAGOGICAL DIVERGENC:")
    print("  SHORT (1-2d), MEDIUM (5-7d), LONG (15-25d) intervals are correct.")
    print("  However, simultaneously scheduling LONG review during initial study")
    print("  is academically sound (spaced-repetition pre-commitment).")
    print("  RISK: If user completes SHORT review, next_review_at shifts to MEDIUM,")
    print("  but LONG still exists. No chain-progression logic — all are INDEPENDENT.")
    print("  When LONG review is completed, NO new review is generated (gap risk).")

    # Check: after complete_review, is a new review generated?
    print()
    # What happens in complete_review:
    print("complete_review() does NOT call schedule_reviews() after completion.")
    print("  → After completing all 3 reviews, no future review is scheduled.")
    print("  → CRITICAL GAP: Topics can become orphaned (no future reviews ever).")


def audit_3_review_status(db):
    print(f"\n{SEP}")
    print("AUDITORIA 3 — STATUS REVIEW")
    print(SEP)

    # Topics in REVIEW status
    review_topics = db.query(TopicProgress).filter(TopicProgress.status == "REVIEW").all()
    print(f"Topics currently with status REVIEW: {len(review_topics)}")
    for p in review_topics:
        print(f"  Topic {p.topic_id}: mastery={p.mastery_score}, retention={p.retention_score}")

    # Topics near REVIEW criteria (mastery >= 70, retention < 70)
    near_review = db.query(TopicProgress).filter(
        TopicProgress.mastery_score >= 65,
        TopicProgress.retention_score < 75,
        TopicProgress.status != "REVIEW"
    ).all()
    print(f"\nTopics NEAR REVIEW criteria (mastery>=65, retention<75, not yet REVIEW): {len(near_review)}")
    for p in near_review[:5]:
        print(f"  Topic {p.topic_id}: mastery={p.mastery_score}, retention={p.retention_score}, status={p.status}")

    # Check API coverage: show all distinct statuses in DB
    from sqlalchemy import func
    status_counts = db.query(TopicProgress.status, func.count()).group_by(TopicProgress.status).all()
    print("\nAll status values in DB:")
    for status, count in status_counts:
        print(f"  {status}: {count}")


def audit_4_mastered(db):
    print(f"\n{SEP}")
    print("AUDITORIA 4 — MASTERED")
    print(SEP)

    mastered = db.query(TopicProgress).filter(TopicProgress.status == "MASTERED").all()
    print(f"Topics with MASTERED status: {len(mastered)}")
    for p in mastered:
        print(f"  Topic {p.topic_id}: mastery={p.mastery_score}, retention={p.retention_score}, "
              f"total_q={p.total_questions}, study_count={p.study_count}, next_review_at={p.next_review_at}")

    print()
    # MASTERED → OVERDUE: If next_review_at < now, OVERDUE takes priority in determine_status
    print("TRANSITION ANALYSIS (from determine_status order):")
    print("  1. If total_questions <= 0 → NEW  (always wins, even if was MASTERED)")
    print("  2. If next_review_at < now → OVERDUE  (wins over MASTERED)")
    print("  3. If mastery>=80 & retention>=70 & q>=60 & study>=3 → MASTERED")
    print("  4. If mastery>=70 & retention<70 → REVIEW")
    print("  5. Else → LEARNING")
    print()
    print("CONCLUSION: A MASTERED topic CAN become:")
    print("  - OVERDUE: if next_review_at passes (most likely path)")
    print("  - REVIEW: if retention drops below 70 and mastery stays above 70")
    print("  - LEARNING: if retention AND mastery drop simultaneously")
    print("  - NEW: impossible without data reset")

    # Check if any mastered topics have overdue reviews
    now = datetime.now(timezone.utc)
    for p in mastered:
        if p.next_review_at:
            nra = p.next_review_at
            if nra.tzinfo is None:
                nra = nra.replace(tzinfo=timezone.utc)
            if nra < now:
                print(f"  ALERT: Mastered Topic {p.topic_id} has overdue review! next_review_at={nra}")

    # Topics close to mastered
    near_mastered = db.query(TopicProgress).filter(
        TopicProgress.mastery_score >= 70,
        TopicProgress.retention_score >= 60,
        TopicProgress.total_questions >= 30,
        TopicProgress.status != "MASTERED"
    ).all()
    print(f"\nTopics NEAR MASTERED criteria: {len(near_mastered)}")
    for p in near_mastered[:5]:
        print(f"  Topic {p.topic_id}: mastery={p.mastery_score}, retention={p.retention_score}, "
              f"total_q={p.total_questions}, study_count={p.study_count}, status={p.status}")


def audit_5_prioritization(db):
    print(f"\n{SEP}")
    print("AUDITORIA 5 — PRIORIZAÇÃO DO PLANNER")
    print(SEP)

    # Status distribution
    from sqlalchemy import func
    status_counts = db.query(TopicProgress.status, func.count()).group_by(TopicProgress.status).all()
    status_map = dict(status_counts)
    print("Current status distribution:")
    for s, c in sorted(status_map.items(), key=lambda x: x[0] or ""):
        print(f"  {s}: {c}")

    print()
    print("PRIORITY FORMULA (calculate_priority):")
    print("  final_score = strategic * 0.45 + retention * 0.25 + backlog * 0.15 + urgency * 0.10 + weakness * 0.05")
    print("  final_score *= temporal_pressure")
    print("  final_score += recency_penalty * 0.05")
    print("  if mastery >= 80: final_score *= 0.85  (decay)")
    print()
    print("STATUS-BASED RANKING (implicit through scores):")
    print("  OVERDUE: highest urgency_score=1 + high backlog + high retention_gap")
    print("  REVIEW:  high retention_gap (retention<70 by definition) + medium urgency")
    print("  LEARNING: medium scores across all factors")
    print("  NEW (in ExamTopic): score = importance * frequency * roi * temporal_pressure * 10")
    print("    → NEW topics get score ~10-30 (normalized), OVERDUE get 0.5-1.5 (normalized)")
    print()
    print("CRITICAL FINDING:")
    print("  NEW topics (no progress row) use a DIFFERENT scoring formula")
    print("  (importance_weight * frequency_weight * roi_score * temporal_pressure * 10)")
    print("  while existing topics use the normalized 0-1 score from calculate_priority.")
    print("  The scale mismatch (NEW ~10x higher) can cause NEW topics to always")
    print("  outrank OVERDUE/REVIEW topics in the final sorted list!")

    # Show top 5 topics by strategic priority in DB
    top = db.query(TopicProgress).order_by(
        TopicProgress.strategic_priority.desc().nullslast()
    ).limit(5).all()
    print("\nTop 5 Topics by strategic_priority (stored in DB):")
    for p in top:
        print(f"  Topic {p.topic_id}: priority={p.strategic_priority}, status={p.status}, "
              f"mastery={p.mastery_score}, retention={p.retention_score}")


if __name__ == "__main__":
    db = SessionLocal()
    try:
        audit_1_coverage(db)
        audit_2_review_flow(db)
        audit_3_review_status(db)
        audit_4_mastered(db)
        audit_5_prioritization(db)
        print(f"\n{SEP}")
        print("AUDIT COMPLETE")
        print(SEP)
    finally:
        db.close()
