import {
    AlertTriangle,
    CheckCircle2,
    Clock3,
    Brain
} from "lucide-react"

export function TopicRow({ topic }: any) {

    const retention = Math.round(topic.retention_score ?? 0)
    const accuracy = Math.round(topic.accuracy ?? 0)

    const critical =
        retention < 30 || accuracy < 50

    return (
        <div
            className="
                flex items-center justify-between
                rounded-xl
                border border-white/5
                bg-black/20
                px-4 py-3
                transition-all
                hover:border-cyan-500/20
                hover:bg-white/[0.03]
            "
        >

            <div className="flex items-center gap-3">

                {critical ? (
                    <AlertTriangle className="h-4 w-4 text-red-400" />
                ) : retention > 70 ? (
                    <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                ) : (
                    <Brain className="h-4 w-4 text-cyan-400" />
                )}

                <div>

                    <p className="font-medium text-white">
                        {topic.name}
                    </p>

                    <div className="mt-1 flex items-center gap-3 text-xs text-white/40">

                        <span>
                            {topic.total_questions ?? 0} questões
                        </span>

                        <span>
                            {accuracy}% precisão
                        </span>

                        <span>
                            {retention}% retenção
                        </span>

                    </div>

                </div>

            </div>

            <div className="flex items-center gap-3">

                {topic.pending_reviews > 0 && (
                    <div
                        className="
                            flex items-center gap-1
                            rounded-full
                            bg-orange-500/10
                            px-2 py-1
                            text-xs text-orange-300
                        "
                    >
                        <Clock3 className="h-3 w-3" />
                        {topic.pending_reviews} rev.
                    </div>
                )}

                <div
                    className="
                        h-2 w-20 overflow-hidden
                        rounded-full bg-white/10
                    "
                >
                    <div
                        className={`
                            h-full rounded-full
                            ${critical
                                ? "bg-red-400"
                                : "bg-gradient-to-r from-cyan-400 to-purple-500"
                            }
                        `}
                        style={{
                            width: `${accuracy}%`
                        }}
                    />
                </div>

            </div>

        </div>
    )
}