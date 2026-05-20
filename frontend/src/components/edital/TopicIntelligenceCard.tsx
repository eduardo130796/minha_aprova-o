import {
    AlertTriangle,
    Brain,
    ShieldAlert
} from "lucide-react"

export function TopicIntelligenceCard({ topic }: any) {

    const critical =
        topic.status === "critical"

    return (
        <div
            className={`
                rounded-2xl
                border
                p-5
                transition-all
                duration-300
                hover:scale-[1.02]
                hover:border-cyan-500/30

                ${critical
                    ? "border-red-500/30 bg-red-500/5"
                    : "border-white/10 bg-white/[0.03]"
                }
            `}
        >

            <div className="flex items-start justify-between">

                <div>

                    <h3 className="text-lg font-semibold text-white">
                        {topic.name}
                    </h3>

                    <p className="mt-1 text-sm text-white/40">
                        {topic.total_questions ?? 0} questões
                    </p>

                </div>

                {critical ? (
                    <AlertTriangle className="text-red-400" />
                ) : (
                    <Brain className="text-cyan-400" />
                )}

            </div>

            <div className="mt-6 grid grid-cols-2 gap-3">

                <Metric
                    label="Domínio"
                    value={`${Math.round(topic.domain_score ?? 0)}%`}
                />

                <Metric
                    label="Retenção"
                    value={`${Math.round(topic.retention_score ?? 0)}%`}
                />

                <Metric
                    label="Precisão"
                    value={`${Math.round(topic.accuracy ?? 0)}%`}
                />

                <Metric
                    label="Maestria"
                    value={`${Math.round(topic.mastery_score ?? 0)}%`}
                />

            </div>

            {topic.risk_info && (
                <div
                    className="
                        mt-5
                        rounded-xl
                        border border-red-500/20
                        bg-red-500/5
                        p-3
                    "
                >

                    <div className="flex gap-2">

                        <ShieldAlert className="w-4 h-4 text-red-400 mt-0.5" />

                        <div>

                            <p className="text-sm font-medium text-red-300">
                                Risco Detectado
                            </p>

                            <p className="mt-1 text-xs text-red-200/70">
                                {topic.risk_info.message}
                            </p>

                        </div>

                    </div>

                </div>
            )}

            {topic.factors && (
                <div className="mt-5 flex flex-wrap gap-2">

                    <FactorBadge
                        label="Domínio"
                        value={topic.factors.domain_impact}
                    />

                    <FactorBadge
                        label="Retenção"
                        value={topic.factors.retention_impact}
                    />

                    <FactorBadge
                        label="Importância"
                        value={topic.factors.importance_impact}
                    />

                </div>
            )}

            <button
                className="
                    mt-6
                    w-full
                    rounded-xl
                    bg-gradient-to-r
                    from-cyan-500
                    to-purple-500
                    py-3
                    font-semibold
                    text-white
                    transition-all
                    hover:opacity-90
                "
            >
                Registrar Estudo
            </button>

        </div>
    )
}

function Metric({
    label,
    value
}: {
    label: string
    value: string | number
}) {

    return (
        <div
            className="
                rounded-xl
                border border-white/5
                bg-black/20
                p-3
            "
        >

            <p className="text-xs uppercase tracking-wider text-white/40">
                {label}
            </p>

            <p className="mt-2 text-lg font-bold text-white">
                {value}
            </p>

        </div>
    )
}

function FactorBadge({
    label,
    value
}: {
    label: string
    value?: number
}) {

    return (
        <div
            className="
                rounded-full
                border border-cyan-500/20
                bg-cyan-500/10
                px-3 py-1
                text-xs text-cyan-300
            "
        >
            +{Math.round(value ?? 0)}% {label}
        </div>
    )
}