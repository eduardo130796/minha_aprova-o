import {
    Clock3,
    RefreshCcw
} from "lucide-react"

export function PriorityQueue({
    reviews = []
}: any) {

    function getReviewConfig(
        reviewType: number
    ) {

        switch (reviewType) {

            case 1:
                return {
                    label: "Dia 1",
                    color: "text-emerald-300",
                    bg: "bg-emerald-500/10"
                }

            case 2:
                return {
                    label: "Dia 7",
                    color: "text-yellow-300",
                    bg: "bg-yellow-500/10"
                }

            case 3:
                return {
                    label: "Dia 30",
                    color: "text-red-300",
                    bg: "bg-red-500/10"
                }

            default:
                return {
                    label: "Pendente",
                    color: "text-white/60",
                    bg: "bg-white/5"
                }
        }
    }

    if (reviews.length === 0) {

        return (

            <div
                className="
                    rounded-3xl
                    border border-cyan-500/10
                    bg-white/[0.03]
                    p-6
                "
            >

                <div className="flex items-center gap-3">

                    <div
                        className="
                            rounded-xl
                            bg-cyan-500/10
                            p-2
                        "
                    >
                        <RefreshCcw className="h-5 w-5 text-cyan-300" />
                    </div>

                    <div>

                        <h2 className="text-lg font-semibold text-white">
                            Revisões Pendentes
                        </h2>

                        <p className="text-xs text-white/40">
                            Nenhuma revisão pendente
                        </p>

                    </div>

                </div>

            </div>

        )

    }

    return (

        <div
            className="
                rounded-3xl
                border border-cyan-500/10
                bg-white/[0.03]
                p-4
            "
        >

            <div className="flex items-center gap-3">

                <div
                    className="
                        rounded-xl
                        bg-cyan-500/10
                        p-2
                    "
                >
                    <RefreshCcw className="h-5 w-5 text-cyan-300" />
                </div>

                <div>

                    <h2 className="text-lg font-semibold text-white">
                        Revisões Pendentes
                    </h2>

                    <p className="text-xs text-white/40">
                        Revisões organizadas automaticamente
                    </p>

                </div>

            </div>

            <div className="mt-6 space-y-3">

                {reviews.map((review: any) => {

                    const config =
                        getReviewConfig(
                            review.review_type
                        )

                    return (

                        <div
                            key={review.id}
                            className="
                                rounded-2xl
                                border border-white/5
                                bg-black/20
                                p-4
                            "
                        >

                            <div className="flex items-start justify-between gap-4">

                                <div className="min-w-0">

                                    <p
                                        className="
                                            text-xs
                                            font-medium
                                            text-cyan-300
                                        "
                                    >
                                        {review.subject_name}
                                    </p>

                                    <h3
                                        className="
                                            mt-1
                                            line-clamp-2
                                            font-semibold
                                            text-white
                                        "
                                    >
                                        {review.topic_name}
                                    </h3>

                                    <div
                                        className="
                                            mt-3
                                            flex items-center gap-2
                                        "
                                    >

                                        <div
                                            className={`
                                                rounded-full
                                                px-3 py-1
                                                text-xs font-medium
                                                ${config.bg}
                                                ${config.color}
                                            `}
                                        >
                                            Revisão • {config.label}
                                        </div>

                                        <div
                                            className="
                                                flex items-center gap-1
                                                text-xs text-white/40
                                            "
                                        >

                                            <Clock3 className="h-3 w-3" />

                                            Pendente

                                        </div>

                                    </div>

                                </div>

                                <button
                                    className="
                                        rounded-full
                                        bg-cyan-500/10
                                        px-4 py-2
                                        text-sm font-medium
                                        text-cyan-200
                                        transition-all
                                        hover:bg-cyan-500/20
                                    "
                                >
                                    Revisar
                                </button>

                            </div>

                        </div>

                    )

                })}

            </div>

        </div>

    )

}