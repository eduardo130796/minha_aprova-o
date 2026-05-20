import { useState } from "react"

import {
    ChevronDown
} from "lucide-react"

import { TopicCompactRow } from "./TopicCompactRow"

export function SubjectAccordion({ subject }: any) {

    const [expanded, setExpanded] = useState(false)

    const progress =
        Math.round(subject.progress ?? 0)

    return (
        <div
            className="
                overflow-hidden
                rounded-xl
                border border-white/5
                bg-black/20
            "
        >

            <button
                onClick={() => setExpanded(!expanded)}
                className="
                    w-full
                    px-4 py-3
                    text-left
                    transition-all
                    hover:bg-white/[0.02]
                "
            >

                <div className="flex items-center justify-between">

                    <div className="flex items-center gap-3">

                        <h3 className="text-lg font-semibold text-white">
                            {subject.name}
                        </h3>

                        <span className="text-white/40">
                            {subject.studied_count}/
                            {subject.topic_count} concluídos
                        </span>

                    </div>

                    <div className="flex items-center gap-4">

                        <div className="text-xl font-bold text-white">
                            {progress}%
                        </div>

                        <ChevronDown
                            className={`
                                text-white/40
                                transition-transform
                                duration-200
                                ${expanded ? "rotate-180" : ""}
                            `}
                        />

                    </div>

                </div>

                <div className="mt-3">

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
                                to-emerald-400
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

                    <div className="space-y-1 px-5 pb-5">

                        {(subject.topics ?? []).map((topic: any) => (

                            <TopicCompactRow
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