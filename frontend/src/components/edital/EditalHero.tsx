import {
    Brain,
    ShieldAlert,
    Target,
    TrendingUp
} from "lucide-react"

export function EditalHero({
    progress,
    subjects,
    criticalTopics,
    masteredTopics,
    totalTopics
}: any) {

    const mastery =
        Math.round(progress || 0)

    const editalProgress =
        totalTopics > 0
            ? Math.round(
                (
                    masteredTopics /
                    totalTopics
                ) * 100
            )
            : 0

    const strategicMessage = (() => {

        if (
            mastery >= 75 &&
            editalProgress >= 70
        ) {

            return "Seu domínio está em nível competitivo."

        }

        if (
            editalProgress > mastery
        ) {

            return "Você avançou no edital, mas precisa consolidar retenção."

        }

        if (
            criticalTopics > 10
        ) {

            return "Existem muitos tópicos com risco de esquecimento."

        }

        if (
            mastery < 40
        ) {

            return "Seu domínio ainda está em construção."

        }

        return "Seu progresso está evoluindo com consistência."

    })()
    return (

        <div
            className="
                rounded-3xl
                border border-white/10
                bg-gradient-to-br
                from-cyan-500/5
                via-transparent
                to-purple-500/5
                px-6 py-5
            "
        >

            <div
                className="
                    grid grid-cols-12
                    gap-2
                    items-center xl:items-center
                "
            >

                <div
                    className="
                        col-span-12
                        xl:col-span-4
                    "
                >

                    <p
                        className="
                            text-[11px]
                            uppercase
                            tracking-[0.35em]
                            text-cyan-400
                        "
                    >
                        Central Estratégica
                    </p>

                    <h1
                        className="
                            mt-2
                            text-3xl
                            font-bold
                            tracking-tight
                            text-white
                        "
                    >
                        Minha Aprovação
                    </h1>
                    <p
                        className="
                            mt-3
                            max-w-xl
                            text-sm
                            leading-relaxed
                            text-white/50
                        "
                    >
                        {strategicMessage}
                    </p>

                    <div
                        className="
                            mt-5
                            flex gap-5
                        "
                    >

                        <RadialMetric
                            value={editalProgress}
                            label="Cobertura"
                            color="cyan"
                        />

                        <RadialMetric
                            value={mastery}
                            label="Domínio Real"
                            color="purple"
                        />

                    </div>

                </div>

                <div
                    className="
                        col-span-12
                        xl:col-span-5
                    "
                >

                    <div
                        className="
                        flex flex-wrap
                        items-center
                        gap-2
                    "
                    >

                        <InsightBadge
                            icon={TrendingUp}
                            color="cyan"
                            text={`${masteredTopics} estudados`}
                        />

                        <InsightBadge
                            icon={Brain}
                            color="purple"
                            text={`${mastery}% domínio`}
                        />

                        <InsightBadge
                            icon={ShieldAlert}
                            color="red"
                            text={`${criticalTopics} críticos`}
                        />

                        <InsightBadge
                            icon={Target}
                            color="emerald"
                            text={`${subjects} matérias`}
                        />

                    </div>

                </div>

                <div
                    className="
                        col-span-12
                        xl:col-span-3
                    "
                >

                    <div
                        className="
                            grid grid-cols-2
                            gap-2
                        "
                    >

                        <MiniCard
                            label="Dominados"
                            value={masteredTopics}
                        />

                        <MiniCard
                            label="Críticos"
                            value={criticalTopics}
                        />

                        <MiniCard
                            label="Matérias"
                            value={subjects}
                        />

                        <MiniCard
                            label="Tópicos"
                            value={totalTopics}
                        />

                    </div>

                </div>

            </div>

        </div>

    )

}

function InsightBadge({
    icon: Icon,
    text,
    color
}: any) {

    const colors: any = {

        cyan: `
            border-cyan-500/10
            bg-cyan-500/5
            text-cyan-300
        `,

        purple: `
            border-purple-500/10
            bg-purple-500/5
            text-purple-300
        `,

        red: `
            border-red-500/10
            bg-red-500/5
            text-red-300
        `,

        emerald: `
            border-emerald-500/10
            bg-emerald-500/5
            text-emerald-300
        `

    }

    return (

        <div
            className={`
                flex items-center
                gap-2
                rounded-full
                border
                px-3 py-2
                text-xs
                ${colors[color]}
            `}
        >

            <Icon className="h-3.5 w-3.5" />

            <span>
                {text}
            </span>

        </div>

    )

}

function MiniCard({
    label,
    value
}: any) {

    return (

        <div
            className="
                rounded-2xl
                border border-white/10
                bg-black/20
                px-3 py-2.5
            "
        >

            <p
                className="
                    text-xs
                    text-white/40
                "
            >
                {label}
            </p>

            <div
                className="
                    mt-2
                    text-lg
                    font-bold
                    text-white
                "
            >
                {value}
            </div>

        </div>

    )

}

function RadialMetric({
    value,
    label,
    color
}: any) {

    const stroke =
        color === "cyan"
            ? "#22d3ee"
            : "#8b5cf6"

    const radius = 34

    const circumference =
        2 * Math.PI * radius

    const offset =
        circumference -
        (value / 100) *
        circumference

    return (

        <div
            className="
                flex flex-col
                items-center xl:items-center
                gap-2
            "
        >

            <div className="relative">

                <svg
                    width="92"
                    height="92"
                    className="-rotate-90"
                >

                    <circle
                        cx="55"
                        cy="55"
                        r={radius}
                        stroke="rgba(255,255,255,0.08)"
                        strokeWidth="8"
                        fill="transparent"
                    />

                    <circle
                        cx="55"
                        cy="55"
                        r={radius}
                        stroke={stroke}
                        strokeWidth="8"
                        fill="transparent"
                        strokeLinecap="round"
                        strokeDasharray={circumference}
                        strokeDashoffset={offset}
                    />

                </svg>

                <div
                    className="
                        absolute inset-0
                        flex flex-col
                        items-center xl:items-center
                        justify-center
                    "
                >

                    <div
                        className="
                            text-2xl
                            font-bold
                            text-white
                        "
                    >
                        {value}%
                    </div>

                </div>

            </div>

            <p
                className="
                    text-sm
                    text-white/50
                "
            >
                {label}
            </p>

        </div>

    )

}