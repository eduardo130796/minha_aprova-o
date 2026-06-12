from typing import List, Dict


class MissionEngine:

    # =====================================================
    # BUILD DAILY MISSION
    # =====================================================

    @staticmethod
    def build_daily_mission(
        tasks: List[Dict],
        strategy: Dict,
    ) -> Dict:

        # =================================================
        # LIMITS
        # =================================================

        max_tasks = max(

            4,

            strategy[
                "subjects_per_day"
            ] * 2
        )

        max_minutes = strategy[
            "daily_target_minutes"
        ]

        # =================================================
        # SORT PRIORITY
        # =================================================

        tasks = sorted(

            tasks,

            key=lambda x: (
                x.get(
                    "priority_score",
                    0
                )
            ),

            reverse=True,
        )

        selected_tasks = []

        total_minutes = 0

        total_questions = 0

        # =================================================
        # COGNITIVE PROTECTION
        # =================================================

        for task in tasks:

            estimated = task.get(
                "estimated_effort",
                30
            )

            if (
                total_minutes + estimated
                > max_minutes
            ):
                continue

            selected_tasks.append(
                task
            )

            total_minutes += estimated

            total_questions += task.get(
                "questions",
                0
            )

            if len(selected_tasks) >= max_tasks:
                break

        # =================================================
        # OPTIONAL EXTRA TASKS
        # =================================================

        selected_ids = {

            t["topic_id"]
            for t in selected_tasks
        }

        bonus_tasks = [

            task

            for task in tasks

            if task["topic_id"]
            not in selected_ids
        ]

        bonus_tasks = bonus_tasks[:5]

        # =================================================
        # MISSION STATUS
        # =================================================

        return {

            "tasks":
                selected_tasks,

            "bonus_tasks":
                bonus_tasks,

            "daily_goal_tasks":
                len(selected_tasks),

            "daily_goal_questions":
                total_questions,

            "daily_goal_minutes":
                total_minutes,

            "mission_completed":
                False,
        }