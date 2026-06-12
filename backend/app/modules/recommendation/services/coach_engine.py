class CoachEngine:

    @staticmethod
    def generate_coach_insight(
        adherence: float,
        strategy: dict,
        metrics: dict,
    ):

        insights = []

        if adherence < 50:

            insights.append(

                "Sua aderência caiu "
                "nos últimos dias. "
                "A missão foi reduzida "
                "temporariamente para "
                "recuperar consistência."
            )

        elif adherence >= 85:

            insights.append(

                "Sua consistência está alta. "
                "A missão foi intensificada "
                "para acelerar cobertura."
            )

        if metrics["retention"] < 60:

            insights.append(

                "Sua retenção começou "
                "a cair. Revisões terão "
                "prioridade hoje."
            )

        if strategy["mode"] == "survival":

            insights.append(

                "Estamos em reta final. "
                "O foco agora é retenção "
                "e consolidação."
            )

        return insights