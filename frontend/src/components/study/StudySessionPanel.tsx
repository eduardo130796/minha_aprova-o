import { useMemo, useState } from "react"
import {
    Brain,
    ChevronDown,
    Clock3,
    Target
} from "lucide-react"
import { useMutation, useQueryClient } from "@tanstack/react-query"
import { api } from "../../services/api"

const STUDY_TYPES = [
    {
        value: "questions",
        label: "Questões"
    },
    {
        value: "review",
        label: "Revisão"
    },
    {
        value: "theory",
        label: "Teoria"
    },
    {
        value: "flashcards",
        label: "Flashcards"
    },
]

export function StudySessionPanel({
    subjects
}: any) {

    const [expanded, setExpanded] =
        useState(false)


    const queryClient =
        useQueryClient()

    const [form, setForm] =
        useState({
            subject_id: "",
            topic_id: "",
            total_questions: "",
            correct_answers: "",
            duration_minutes: "",
            study_type: "questions",
        })


    const selectedSubject =
        subjects.find(
            (s: any) =>
                String(s.id) ===
                String(form.subject_id)
        )

    const availableTopics =
        selectedSubject?.topics ?? []

    const selectedTopic =
        availableTopics.find(
            (t: any) =>
                String(t.id) ===
                String(form.topic_id)
        )

    const accuracy = useMemo(() => {

        const total =
            Number(form.total_questions)

        const correct =
            Number(form.correct_answers)

        if (!total) return 0

        return Math.round(
            (correct / total) * 100
        )

    }, [
        form.total_questions,
        form.correct_answers
    ])

    const mutation = useMutation({

        mutationFn: async () => {

            const response =
                await api.post(
                    "/study/sessions",
                    {
                        topic_id: Number(
                            form.topic_id
                        ),

                        total_questions: Number(
                            form.total_questions
                        ),

                        correct_answers: Number(
                            form.correct_answers
                        ),

                        duration_minutes: Number(
                            form.duration_minutes
                        ),

                        study_type:
                            form.study_type
                    }
                )

            return response.data

        },

        onSuccess: (
            updatedTopic
        ) => {

            queryClient.setQueryData(
                ["edital-overview"],
                (oldData: any) => {

                    if (!oldData)
                        return oldData

                    return oldData.map(
                        (subject: any) => {

                            const updatedTopics =
                                subject.topics.map(
                                    (topic: any) => {

                                        if (
                                            topic.id !==
                                            updatedTopic.topic_id
                                        ) {

                                            return topic

                                        }

                                        return {

                                            ...topic,

                                            domain_score:
                                                updatedTopic.domain_score,

                                            retention_score:
                                                updatedTopic.retention_score,

                                            mastery_score:
                                                updatedTopic.mastery_score,

                                            strategic_priority:
                                                updatedTopic.strategic_priority,

                                            status:
                                                updatedTopic.status,

                                            total_questions:
                                                updatedTopic.total_questions,

                                            total_correct:
                                                updatedTopic.total_correct,

                                            accuracy:
                                                updatedTopic.total_questions > 0
                                                    ? (
                                                        updatedTopic.total_correct /
                                                        updatedTopic.total_questions
                                                    ) * 100
                                                    : 0,


                                        }

                                    }
                                )

                            const studiedCount =
                                updatedTopics.filter(
                                    (topic: any) =>
                                        topic.total_questions > 0
                                ).length

                            const progress =
                                updatedTopics.length > 0
                                    ? updatedTopics.reduce(
                                        (
                                            acc: number,
                                            topic: any
                                        ) =>
                                            acc + (
                                                topic.mastery_score || 0
                                            ),
                                        0
                                    ) / updatedTopics.length
                                    : 0

                            return {

                                ...subject,

                                studied_count:
                                    studiedCount,

                                progress,

                                topics:
                                    updatedTopics

                            }

                        }
                    )

                }
            )

            setExpanded(false)

            setForm({

                subject_id: "",

                topic_id: "",

                total_questions: "",

                correct_answers: "",

                duration_minutes: "",

                study_type: "questions",

            })

        }


    })

    async function handleSubmit(
        e: any
    ) {

        e.preventDefault()

        mutation.mutate()

    }

    return (
        <div
            className="
                overflow-hidden
                rounded-2xl
                border border-white/10
                bg-white/[0.03]
            "
        >

            <button
                onClick={() =>
                    setExpanded(!expanded)
                }
                className="
                    flex w-full
                    items-center
                    justify-between
                    px-5 py-4
                    transition-all
                    hover:bg-white/[0.02]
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
                        <Brain
                            className="
                                h-5 w-5
                                text-cyan-400
                            "
                        />
                    </div>

                    <div className="text-left">

                        <h2
                            className="
                                text-base
                                font-semibold
                                text-white
                            "
                        >
                            Registrar estudo
                        </h2>

                        <p
                            className="
                                text-xs
                                text-white/40
                            "
                        >
                            Atualize seu progresso
                        </p>

                    </div>

                </div>

                <ChevronDown
                    className={`
                        h-5 w-5
                        text-white/40
                        transition-transform

                        ${expanded
                            ? "rotate-180"
                            : ""
                        }
                    `}
                />

            </button>

            <div
                className={`
                    grid overflow-hidden
                    transition-all duration-300

                    ${expanded
                        ? "grid-rows-[1fr]"
                        : "grid-rows-[0fr]"
                    }
                `}
            >

                <div className="overflow-hidden">

                    <form
                        onSubmit={handleSubmit}
                        className="
                            border-t border-white/5
                            p-5
                        "
                    >

                        <div className="space-y-4">

                            <div className="grid grid-cols-2 gap-3">

                                <MinimalSelect
                                    label="Matéria"
                                    value={
                                        form.subject_id
                                    }
                                    onChange={(value) =>
                                        setForm({
                                            ...form,
                                            subject_id:
                                                value,
                                            topic_id: ""
                                        })
                                    }
                                    options={subjects.map(
                                        (
                                            subject: any
                                        ) => ({
                                            value:
                                                subject.id,
                                            label:
                                                subject.name
                                        })
                                    )}
                                />

                                <MinimalSelect
                                    label="Tópico"
                                    value={
                                        form.topic_id
                                    }
                                    onChange={(value) =>
                                        setForm({
                                            ...form,
                                            topic_id:
                                                value
                                        })
                                    }
                                    options={availableTopics.map(
                                        (
                                            topic: any
                                        ) => ({
                                            value:
                                                topic.id,
                                            label:
                                                topic.name
                                        })
                                    )}
                                />

                            </div>

                            <div className="grid grid-cols-3 gap-3">

                                <MinimalInput
                                    label="Questões"
                                    value={
                                        form.total_questions
                                    }
                                    onChange={(value) =>
                                        setForm({
                                            ...form,
                                            total_questions:
                                                value
                                        })
                                    }
                                />

                                <MinimalInput
                                    label="Acertos"
                                    value={
                                        form.correct_answers
                                    }
                                    onChange={(value) =>
                                        setForm({
                                            ...form,
                                            correct_answers:
                                                value
                                        })
                                    }
                                />

                                <MinimalInput
                                    label="Tempo"
                                    value={
                                        form.duration_minutes
                                    }
                                    onChange={(value) =>
                                        setForm({
                                            ...form,
                                            duration_minutes:
                                                value
                                        })
                                    }
                                />

                            </div>

                            <div className="flex gap-2">

                                {STUDY_TYPES.map(
                                    (type) => (

                                        <button
                                            key={type.value}
                                            type="button"
                                            onClick={() =>
                                                setForm({
                                                    ...form,
                                                    study_type:
                                                        type.value
                                                })
                                            }
                                            className={`
                                                rounded-xl
                                                px-3 py-2
                                                text-xs
                                                transition-all

                                                ${form.study_type ===
                                                    type.value
                                                    ? `
                                                            bg-cyan-500
                                                            text-black
                                                            font-semibold
                                                        `
                                                    : `
                                                            bg-white/[0.03]
                                                            text-white/50
                                                        `
                                                }
                                            `}
                                        >
                                            {
                                                type.label
                                            }
                                        </button>

                                    )
                                )}

                            </div>

                            <div
                                className="
                                    flex items-center
                                    justify-between
                                "
                            >

                                <div
                                    className="
                                        flex items-center
                                        gap-2
                                    "
                                >

                                    <Target
                                        className="
                                            h-4 w-4
                                            text-cyan-400
                                        "
                                    />

                                    <span
                                        className="
                                            text-sm
                                            text-white/60
                                        "
                                    >
                                        Precisão:
                                    </span>

                                    <span
                                        className={`
                                            text-sm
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
                                    </span>

                                </div>

                                <div
                                    className="
                                        flex items-center
                                        gap-2
                                        text-xs
                                        text-white/40
                                    "
                                >

                                    <Clock3
                                        className="
                                            h-4 w-4
                                        "
                                    />

                                    {
                                        selectedTopic
                                            ?.status ??
                                        "Sem status"
                                    }

                                </div>

                            </div>

                            <button
                                disabled={mutation.isPending}
                                className="
                                    w-full
                                    rounded-xl
                                    bg-cyan-500
                                    py-3
                                    text-sm
                                    font-semibold
                                    text-black
                                    transition-all
                                    hover:opacity-90
                                "
                            >
                                {
                                    mutation.isPending
                                        ? "Salvando..."
                                        : "Registrar sessão"
                                }
                            </button>

                        </div>

                    </form>

                </div>

            </div>

        </div>
    )
}

function MinimalInput({
    label,
    value,
    onChange
}: any) {

    return (
        <div>

            <label
                className="
                    mb-1 block
                    text-xs
                    text-white/40
                "
            >
                {label}
            </label>

            <input
                type="number"
                value={value}
                onChange={(e) =>
                    onChange(e.target.value)
                }
                className="
                    w-full
                    rounded-xl
                    border border-white/5
                    bg-black/20
                    px-3 py-3
                    text-sm text-white
                    outline-none
                "
            />

        </div>
    )
}

function MinimalSelect({
    label,
    value,
    onChange,
    options
}: any) {

    return (
        <div>

            <label
                className="
                    mb-1 block
                    text-xs
                    text-white/40
                "
            >
                {label}
            </label>

            <select
                value={value}
                onChange={(e) =>
                    onChange(e.target.value)
                }
                className="
                    w-full
                    rounded-xl
                    border border-white/5
                    bg-black/20
                    px-3 py-3
                    text-sm text-white
                    outline-none
                "
            >

                <option value="">
                    Selecione
                </option>

                {options.map(
                    (option: any) => (

                        <option
                            key={option.value}
                            value={option.value}
                        >
                            {option.label}
                        </option>

                    )
                )}

            </select>

        </div>
    )
}