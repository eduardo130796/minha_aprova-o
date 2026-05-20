import {
    Sparkles,
    BrainCircuit,
    Target
} from "lucide-react"

interface Props {

    insight?: {

        message?: string
        strategy?: string
        motivation?: string

    }

    generatedAt?: string
}

export function AIRecommendationCard({

    insight,
    generatedAt

}: Props) {

    if (!insight) {
        return null
    }

    return (

        <div
            className="
                rounded-3xl
                border border-violet-500/10
                bg-gradient-to-br
                from-violet-500/10
                to-fuchsia-500/5
                p-5
            "
        >

            <div className="flex items-center gap-3">

                <div
                    className="
                        rounded-2xl
                        bg-violet-500/10
                        p-3
                    "
                >
                    <Sparkles
                        className="
                            h-5 w-5
                            text-violet-300
                        "
                    />
                </div>

                <div>

                    <h2
                        className="
                            text-lg
                            font-semibold
                            text-white
                        "
                    >
                        IA Estratégica
                    </h2>

                    <p
                        className="
                            text-xs
                            text-white/40
                        "
                    >
                        Insight gerado para hoje
                    </p>

                </div>

            </div>

            <div className="mt-6 space-y-4">

                <div
                    className="
                        rounded-2xl
                        border border-white/5
                        bg-black/20
                        p-4
                    "
                >

                    <div
                        className="
                            mb-2 flex
                            items-center gap-2
                        "
                    >
                        <BrainCircuit
                            className="
                                h-4 w-4
                                text-violet-300
                            "
                        />

                        <span
                            className="
                                text-sm font-medium
                                text-white
                            "
                        >
                            Análise
                        </span>

                    </div>

                    <p
                        className="
                            text-sm leading-relaxed
                            text-white/70
                        "
                    >
                        {insight.message}
                    </p>

                </div>

                <div
                    className="
                        rounded-2xl
                        border border-white/5
                        bg-black/20
                        p-4
                    "
                >

                    <div
                        className="
                            mb-2 flex
                            items-center gap-2
                        "
                    >
                        <Target
                            className="
                                h-4 w-4
                                text-cyan-300
                            "
                        />

                        <span
                            className="
                                text-sm font-medium
                                text-white
                            "
                        >
                            Estratégia
                        </span>

                    </div>

                    <p
                        className="
                            text-sm leading-relaxed
                            text-white/70
                        "
                    >
                        {insight.strategy}
                    </p>

                </div>

                <div
                    className="
                        rounded-2xl
                        border border-white/5
                        bg-black/20
                        p-4
                    "
                >

                    <p
                        className="
                            text-sm italic
                            leading-relaxed
                            text-emerald-300
                        "
                    >
                        {insight.motivation}
                    </p>

                </div>

            </div>

            {

                generatedAt && (

                    <p
                        className="
                            mt-4 text-[11px]
                            text-white/30
                        "
                    >
                        Atualizado em{" "}

                        {
                            new Date(
                                generatedAt
                            ).toLocaleString(
                                "pt-BR"
                            )
                        }
                    </p>

                )

            }

        </div>

    )
}