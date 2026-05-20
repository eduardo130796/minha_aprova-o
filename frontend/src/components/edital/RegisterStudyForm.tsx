import { useState } from "react"

import { api } from "../../services/api"

export function RegisterStudyForm({
    topics
}: any) {

    const [form, setForm] = useState({
        topic_id: "",
        total_questions: "",
        correct_answers: "",
        study_type: "questions",
        duration_minutes: "",
        notes: ""
    })

    async function handleSubmit(
        e: any
    ) {

        e.preventDefault()

        await api.post(
            "/study-sessions",
            {
                ...form,
                topic_id: Number(form.topic_id),
                total_questions: Number(form.total_questions),
                correct_answers: Number(form.correct_answers),
                duration_minutes: Number(
                    form.duration_minutes
                )
            }
        )

        window.location.reload()
    }

    return (
        <form
            onSubmit={handleSubmit}
            className="
                rounded-3xl
                border border-white/10
                bg-white/[0.03]
                p-6
                space-y-4
            "
        >

            <h2 className="text-xl font-semibold text-white">
                Registrar Estudo
            </h2>

            <select
                value={form.topic_id}
                onChange={(e) =>
                    setForm({
                        ...form,
                        topic_id: e.target.value
                    })
                }
                className="
                    w-full rounded-xl
                    bg-black/30 p-3 text-white
                "
            >

                <option value="">
                    Selecione o tópico
                </option>

                {topics.map((topic: any) => (
                    <option
                        key={topic.id}
                        value={topic.id}
                    >
                        {topic.name}
                    </option>
                ))}

            </select>

            <div className="grid grid-cols-2 gap-3">

                <input
                    type="number"
                    placeholder="Questões"
                    value={form.total_questions}
                    onChange={(e) =>
                        setForm({
                            ...form,
                            total_questions:
                                e.target.value
                        })
                    }
                    className="
                        rounded-xl
                        bg-black/30
                        p-3 text-white
                    "
                />

                <input
                    type="number"
                    placeholder="Acertos"
                    value={form.correct_answers}
                    onChange={(e) =>
                        setForm({
                            ...form,
                            correct_answers:
                                e.target.value
                        })
                    }
                    className="
                        rounded-xl
                        bg-black/30
                        p-3 text-white
                    "
                />

            </div>

            <button
                type="submit"
                className="
                    w-full rounded-xl
                    bg-cyan-500 py-3
                    font-semibold text-black
                "
            >
                Registrar estudo
            </button>

        </form>
    )
}