import { useState } from "react"

import {
    ChevronDown,
    AlertTriangle
} from "lucide-react"

import { TopicRow } from "./TopicRow"

export function SubjectSection({ subject }: any) {

    const [expanded, setExpanded] = useState(false)

    const progress =
        Math.round(subject.progress ?? 0)

    const criticalCount =
        (subject.topics ?? []).filter(
            (topic: any) =>
                (topic.retention_score ?? 0) < 30
        ).length

    return (
        <div
            className="
                overflow-hidden
                rounded-3xl
                border border-white/10
                bg-white/[0.03]
                transition-all
            "
        >

            <button
                onClick={() => setExpanded(!expanded)}
                className="
                    w-full
                    p-6
                    text-left
                    transition-all
                    hover:bg-white/[0.02]
                "
            >

                <div className="flex items-start justify-between">

                    <div>

                        <div className="flex items-center gap-3">

                            <h2 className="text-2xl font-bold text-white">
                                {subject.name}
                            </h2>

                            {criticalCount > 0 && (
                                <div
                                    className="
                                        flex items-center gap-1
                                        rounded-full
                                        bg-red-500/10
                                        px-2 py-1
                                        text-xs text-red-300
                                    "
                                >
                                    <AlertTriangle className="h-3 w-3" />

                                    {criticalCount} críticos
                                </div>
                            )}

                        </div>

                        <p className="mt-1 text-sm text-white/40">
                            {subject.studied_count ?? 0}/
                            {subject.topic_count ?? 0} tópicos concluídos
                        </p>

                    </div>

                    <div className="flex items-center gap-4">

                        <div className="text-right">

                            <div className="text-2xl font-bold text-white">
                                {progress}%
                            </div>

                            <div className="text-xs text-white/40">
                                progresso
                            </div>

                        </div>

                        <ChevronDown
                            className={`
                                text-white/40
                                transition-transform
                                duration-300
                                ${expanded ? "rotate-180" : ""}
                            `}
                        />

                    </div>

                </div>

                <div className="mt-5">

                    <div
                        className="
                            h-2 overflow-hidden
                            rounded-full bg-white/10
                        "
                    >

                        <div
                            className="
                                h-full rounded-full
                                bg-gradient-to-r
                                from-cyan-400
                                to-purple-500
                            "
                            style={{
                                width: `${progress}%`
                            }}
                        />

                    </div>

                </div>

            </button>

            <div
                className={`
                    grid transition-all duration-300
                    ${expanded
                        ? "grid-rows-[1fr]"
                        : "grid-rows-[0fr]"
                    }
                `}
            >

                <div className="overflow-hidden">

                    <div className="space-y-3 px-6 pb-6">

                        {(subject.topics ?? []).map((topic: any) => (

                            <TopicRow
                                key={topic.id}
                                topic={topic}
                            />

                        ))}

                    </div>

                </div>

            </div>

        </div>
    )
}