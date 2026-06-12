from typing import Dict, List, Any


class DecisionService:

    # =========================================================
    # READINESS TRANSLATION
    # =========================================================

    @staticmethod
    def translate_readiness(
        score: float,
        risk: str,
    ) -> str:
        """
        Converts raw strategic metrics into
        a human-centered strategic briefing.
        """

        score = score or 0
        risk = (risk or "").lower()

        if score >= 85:
            return (
                "Domínio estratégico consolidado. "
                "O foco agora é manutenção, revisão "
                "e blindagem dos pontos fortes."
            )

        if score >= 60:
            return (
                "Sólida evolução estratégica. "
                "Estamos consolidando os pilares "
                "mais relevantes do edital."
            )

        if risk == "critical":
            return (
                "Alerta competitivo: existem gargalos "
                "que precisam de intervenção imediata "
                "para preservar sua evolução."
            )

        if risk == "high":
            return (
                "Momento de aceleração estratégica. "
                "Precisamos aumentar a cobertura "
                "dos tópicos prioritários."
            )

        return (
            "Fase de construção estratégica. "
            "Estamos fortalecendo a base dos "
            "assuntos mais importantes."
        )

    # =========================================================
    # PRIMARY MISSION GOAL
    # =========================================================

    @staticmethod
    def identify_primary_mission_goal(
        bottlenecks: List[Dict],
        adherence: float,
    ) -> str:
        """
        Defines today's macro strategic mission.
        """

        adherence = adherence or 0
        bottlenecks = bottlenecks or []

        # -----------------------------------------------------
        # LOW ADHERENCE
        # -----------------------------------------------------

        if adherence < 60:
            return (
                "RECUPERAÇÃO DE RITMO: "
                "Missão otimizada para recuperar "
                "consistência sem sobrecarga."
            )

        # -----------------------------------------------------
        # STRATEGIC BOTTLENECK
        # -----------------------------------------------------

        if bottlenecks:

            main_bottleneck = (
                bottlenecks[0]
                if isinstance(bottlenecks[0], dict)
                else {}
            )

            subject = main_bottleneck.get(
                "subject",
                "disciplina crítica",
            )

            return (
                f"ATAQUE AO GARGALO: "
                f"Foco estratégico em {subject} "
                f"para reduzir riscos competitivos."
            )

        # -----------------------------------------------------
        # DEFAULT
        # -----------------------------------------------------

        return (
            "AVANÇO ESTRATÉGICO: "
            "Evolução equilibrada com foco "
            "em manutenção e expansão sustentável."
        )

    # =========================================================
    # FOCUS AREAS
    # =========================================================

    @staticmethod
    def extract_focus_areas(
        bottlenecks: List[Dict]
    ) -> List[str]:
        """
        Extracts clean focus areas safely.
        """

        if not bottlenecks:
            return []

        focus_areas = []

        for item in bottlenecks[:2]:

            if not isinstance(item, dict):
                continue

            subject = item.get("subject")

            if subject:
                focus_areas.append(subject)

        return focus_areas

    # =========================================================
    # STRATEGIC BRIEFING
    # =========================================================

    @staticmethod
    def format_strategic_explanation(
        readiness_data: Dict[str, Any],
        evaluation_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Generates the Strategic Briefing Layer.

        Converts backend metrics into:
        - emotional clarity
        - strategic direction
        - reduced decision fatigue
        """

        readiness_data = readiness_data or {}
        evaluation_data = evaluation_data or {}

        readiness_score = readiness_data.get(
            "readiness_score",
            0,
        )

        risk_level = readiness_data.get(
            "risk_level",
            "unknown",
        )

        bottlenecks = readiness_data.get(
            "bottlenecks",
            [],
        )

        adherence = evaluation_data.get(
            "adherence_pct",
            0,
        )

        return {
            "status": (
                DecisionService.translate_readiness(
                    readiness_score,
                    risk_level,
                )
            ),

            "mission_goal": (
                DecisionService.identify_primary_mission_goal(
                    bottlenecks,
                    adherence,
                )
            ),

            "focus_areas": (
                DecisionService.extract_focus_areas(
                    bottlenecks
                )
            ),

            "meta": {
                "risk": risk_level,
                "readiness": readiness_score,
                "adherence": adherence,
            },
        }