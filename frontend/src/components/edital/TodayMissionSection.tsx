import {
  AlertTriangle,
  BookOpen,
  Brain,
  CheckCircle2
} from "lucide-react";

interface Task {
  id?: number;

  type: string;

  priority: string;

  subject: string;

  topic: string;

  questions?: number;

  reason?: string;

  completed?: boolean;

  auto_completed?: boolean;
}

interface Props {
  tasks: Task[];
}

const priorityBorders: Record<string, string> = {

  critical: "border-red-500/30",

  high: "border-orange-500/30",

  medium: "border-yellow-500/30",

  low: "border-zinc-700",

};

const typeIcons: Record<string, JSX.Element> = {

  review:
    <Brain size={14} />,

  overdue:
    <AlertTriangle size={14} />,

  study:
    <BookOpen size={14} />,

  new_topic:
    <BookOpen size={14} />,

  practice:
    <CheckCircle2 size={14} />,

};

function TaskCard({
  task
}: {
  task: Task
}) {

  return (

    <div
      className={`
        border
        rounded-xl
        px-3
        py-3
        bg-zinc-900/70
        backdrop-blur-sm
        hover:border-zinc-500
        transition-all
        ${priorityBorders[
          task.priority?.toLowerCase()
        ] || "border-zinc-800"}
      `}
    >

      {/* top */}
      <div className="flex items-start justify-between gap-3">

        <div className="flex gap-2 min-w-0">

          <div
            className="
              h-7 w-7
              rounded-lg
              bg-black/30
              border border-white/5
              flex items-center justify-center
              shrink-0
            "
          >
            {
              typeIcons[
                task.type?.toLowerCase()
              ]
            }
          </div>

          <div className="min-w-0">

            <h3
              className="
                text-sm
                font-medium
                leading-snug
                line-clamp-2
              "
            >
              {task.topic}
            </h3>

            <p
              className="
                text-[11px]
                text-zinc-500
                mt-1
              "
            >
              {task.subject}
            </p>

          </div>

        </div>

        <div className="text-right shrink-0">

          <p
            className="
              text-lg
              font-bold
              leading-none
            "
          >
            {task.questions || 0}
          </p>

          <p
            className="
              text-[9px]
              uppercase
              tracking-wider
              text-zinc-500
              mt-1
            "
          >
            questões
          </p>

        </div>

      </div>

      {/* footer */}
      <div
        className="
          flex items-center
          justify-between
          mt-3
        "
      >

        <span
          className="
            text-[10px]
            uppercase
            tracking-wider
            text-zinc-400
          "
        >
          {task.type}
        </span>

        <span
          className="
            text-[10px]
            uppercase
            tracking-wider
            text-zinc-500
          "
        >
          {task.priority}
        </span>

      </div>

      {/* reason */}
      {task.reason && (

        <p
          className="
            text-[11px]
            text-zinc-400
            mt-3
            leading-relaxed
            line-clamp-2
          "
        >
          {task.reason}
        </p>

      )}

    </div>

  );

}

export default function TodayMissionSection({
  tasks
}: Props) {

  const reviewTasks = tasks.filter(
    (t) =>
      t.type === "review"
      ||
      t.type === "overdue"
  );

  const studyTasks = tasks.filter(
    (t) =>
      t.type === "study"
      ||
      t.type === "new_topic"
  );

  const practiceTasks = tasks.filter(
    (t) =>
      t.type === "practice"
  );

  return (

    <div className="space-y-5">

      {/* HEADER */}
      <div>

        <h2
          className="
            text-xl
            font-semibold
            tracking-tight
          "
        >
          Missão de Hoje
        </h2>

        <p
          className="
            text-xs
            text-zinc-500
            mt-1
          "
        >
          Prioridades recalculadas dinamicamente.
        </p>

      </div>

      {/* GRID */}
      <div
        className="
          grid
          grid-cols-1
          xl:grid-cols-3
          gap-4
          items-start
        "
      >

        {/* ===================== */}
        {/* REVISÕES */}
        {/* ===================== */}

        <div className="space-y-3">

          <div
            className="
              flex items-center
              justify-between
            "
          >

            <h3
              className="
                text-sm
                font-semibold
                uppercase
                tracking-wider
                text-red-400
              "
            >
              Revisões
            </h3>

            <span
              className="
                text-xs
                text-zinc-500
              "
            >
              {reviewTasks.length}
            </span>

          </div>

          <div className="space-y-3">

            {reviewTasks.map((task, index) => (

              <TaskCard
                key={`review-${index}`}
                task={task}
              />

            ))}

          </div>

        </div>

        {/* ===================== */}
        {/* ESTUDO */}
        {/* ===================== */}

        <div className="space-y-3">

          <div
            className="
              flex items-center
              justify-between
            "
          >

            <h3
              className="
                text-sm
                font-semibold
                uppercase
                tracking-wider
                text-orange-400
              "
            >
              Estudo do Dia
            </h3>

            <span
              className="
                text-xs
                text-zinc-500
              "
            >
              {studyTasks.length}
            </span>

          </div>

          <div className="space-y-3">

            {studyTasks.map((task, index) => (

              <TaskCard
                key={`study-${index}`}
                task={task}
              />

            ))}

          </div>

        </div>

        {/* ===================== */}
        {/* PRÁTICA */}
        {/* ===================== */}

        <div className="space-y-3">

          <div
            className="
              flex items-center
              justify-between
            "
          >

            <h3
              className="
                text-sm
                font-semibold
                uppercase
                tracking-wider
                text-yellow-400
              "
            >
              Prática
            </h3>

            <span
              className="
                text-xs
                text-zinc-500
              "
            >
              {practiceTasks.length}
            </span>

          </div>

          <div className="space-y-3">

            {practiceTasks.map((task, index) => (

              <TaskCard
                key={`practice-${index}`}
                task={task}
              />

            ))}

          </div>

        </div>

      </div>

    </div>

  );

}