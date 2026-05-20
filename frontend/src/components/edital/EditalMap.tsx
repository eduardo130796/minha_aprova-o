import { BookOpen } from "lucide-react"

import { SubjectAccordion } from "./SubjectAccordion"

export function EditalMap({ subjects }: any) {

    const totalTopics =
        subjects.reduce(
            (acc: number, subject: any) =>
                acc + (subject.topic_count ?? 0),
            0
        )

    const studiedTopics =
        subjects.reduce(
            (acc: number, subject: any) =>
                acc + (subject.studied_count ?? 0),
            0
        )

    return (
        <div
            className="
                rounded-3xl
                border border-white/10
                bg-white/[0.03]
                p-6
            "
        >

            <div className="flex items-start justify-between">

                <div className="flex items-start gap-4">

                    <div
                        className="
                            rounded-2xl
                            bg-emerald-500/10
                            p-3
                        "
                    >
                        <BookOpen className="h-6 w-6 text-emerald-400" />
                    </div>

                    <div>

                        <h2 className="text-xl font-semibold text-white">
                            Mapa do Edital
                        </h2>

                        <p className="mt-1 text-white/40">
                            {studiedTopics} de {totalTopics} tópicos dominados
                        </p>

                    </div>

                </div>

                <div className="flex gap-4 text-sm text-white/50">

                    <Legend color="bg-zinc-500" label="Não iniciado" />
                    <Legend color="bg-yellow-400" label="Estudando" />
                    <Legend color="bg-cyan-400" label="Revisando" />
                    <Legend color="bg-emerald-400" label="Dominado" />
                    <Legend color="bg-red-400" label="Crítico" />

                </div>

            </div>

            <div className="mt-5 space-y-3">

                {subjects.map((subject: any) => (

                    <SubjectAccordion
                        key={subject.id}
                        subject={subject}
                    />

                ))}

            </div>

        </div>
    )
}

function Legend({
    color,
    label
}: {
    color: string
    label: string
}) {

    return (
        <div className="flex items-center gap-2">

            <div className={`h-2 w-2 rounded-full ${color}`} />

            <span>{label}</span>

        </div>
    )
}