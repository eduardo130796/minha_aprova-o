import { Star, Lock } from 'lucide-react';
import { cn } from '@/lib/utils';
import TaskCard from './TaskCard';

/**
 * BonusMissionCard – shown below the main task list.
 *
 * When bonus_unlocked is false → shows a locked card with progress.
 * When bonus_unlocked is true  → shows ⭐ bonus tasks.
 */
export default function BonusMissionCard({
  bonusUnlocked,
  bonusTasks = [],
  completedCount,
  totalCount,
}) {
  if (!bonusUnlocked) {
    const progress = totalCount > 0 ? Math.round((completedCount / totalCount) * 100) : 0;

    return (
      <div className="rounded-xl border border-border/40 bg-card/50 p-5 space-y-3 relative overflow-hidden">
        {/* Subtle glow hint */}
        <div className="absolute inset-0 bg-gradient-to-br from-amber-400/5 to-transparent pointer-events-none" />

        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-full bg-muted flex items-center justify-center shrink-0">
            <Lock className="w-3.5 h-3.5 text-muted-foreground" />
          </div>
          <div>
            <p className="text-sm font-semibold text-foreground">Missão Bônus</p>
            <p className="text-[11px] text-muted-foreground">
              Conclua sua missão principal para desbloquear desafios extras
            </p>
          </div>
        </div>

        {/* Progress bar */}
        <div className="space-y-1.5">
          <div className="flex justify-between text-[10px] text-muted-foreground">
            <span>Progresso</span>
            <span>{completedCount}/{totalCount} tarefas concluídas</span>
          </div>
          <div className="h-1.5 rounded-full bg-muted overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-amber-400/60 to-amber-400 transition-all duration-700 ease-out"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>
      </div>
    );
  }

  // Unlocked state
  const pendingBonus = bonusTasks.filter((t) => !t.completed);
  const doneBonus = bonusTasks.filter((t) => t.completed);

  return (
    <div className="space-y-3">
      {/* Header */}
      <div className="flex items-center gap-2 px-0.5">
        <Star className="w-4 h-4 text-amber-400 fill-amber-400" />
        <h2 className="text-xs font-semibold uppercase tracking-wider text-amber-400">
          Missão Bônus
        </h2>
        <span className="text-[10px] text-muted-foreground ml-auto">
          {bonusTasks.length} tarefa{bonusTasks.length !== 1 ? 's' : ''} extra
          {bonusTasks.length !== 1 ? 's' : ''}
        </span>
      </div>

      {/* Unlock celebration banner */}
      <div className="rounded-lg border border-amber-400/30 bg-amber-400/5 px-4 py-3">
        <p className="text-xs text-amber-400 font-medium">
          🎉 Missão principal concluída! Você desbloqueou tarefas extras para acelerar sua cobertura.
        </p>
      </div>

      {/* Bonus task list */}
      {bonusTasks.length === 0 ? (
        <p className="text-xs text-muted-foreground text-center py-4">
          Nenhuma tarefa bônus disponível para hoje.
        </p>
      ) : (
        <div className="space-y-2">
          {pendingBonus.map((task, i) => (
            <TaskCard key={task.id} task={task} index={i} />
          ))}
          {doneBonus.map((task, i) => (
            <TaskCard key={task.id} task={task} index={pendingBonus.length + i} />
          ))}
        </div>
      )}
    </div>
  );
}
