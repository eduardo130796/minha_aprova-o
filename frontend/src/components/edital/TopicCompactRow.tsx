import {
    AlertTriangle,
    BookOpen,
    Brain,
    CheckCircle2
} from "lucide-react"

export function TopicCompactRow({ topic }: any) {

    const retention =
        Math.round(topic.retention_score ?? 0)

    const accuracy =
        Math.round(topic.accuracy ?? 0)

    const critical =
        retention < 30

    const mastered =
        accuracy >= 85

    return (
        <div
            className="
                flex items-center justify-between
                rounded-xl
                px-3 py-2
                transition-all
                hover:bg-white/[0.03]
            "
        >

            <div className="flex items-center gap-4">

                {critical ? (
                    <AlertTriangle className="h-4 w-4 text-red-400" />
                ) : mastered ? (
                    <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                ) : retention > 50 ? (
                    <Brain className="h-4 w-4 text-cyan-400" />
                ) : (
                    <BookOpen className="h-4 w-4 text-yellow-400" />
                )}

                <div>

                    <p className="text-sm font-medium text-white">
                        {topic.name}
                    </p>

                </div>

            </div>

            <div className="flex items-center gap-4 text-xs">

                <div className="text-white/50">
                    {topic.total_questions ?? 0} questões
                </div>

                <div
                    className={`
                        font-semibold
                        ${accuracy >= 80
                            ? "text-emerald-400"
                            : accuracy >= 60
                                ? "text-yellow-400"
                                : "text-red-400"
                        }
                    `}
                >
                    {accuracy}%
                </div>

                <div className="text-white/50">
                    {topic.pending_reviews ?? 0} rev.
                </div>

                <div
                    className="
                        h-2 w-12 overflow-hidden
                        rounded-full bg-white/10
                    "
                >

                    <div
                        className={`
                            h-full rounded-full
                            ${critical
                                ? "bg-red-400"
                                : "bg-emerald-400"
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