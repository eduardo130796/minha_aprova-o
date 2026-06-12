import { cn } from '@/lib/utils';
import { TrendingUp, RotateCcw, Brain, Zap, AlertTriangle } from 'lucide-react';

const STRATEGY_MAP = {
  study:    { label: 'Avanço',        icon: TrendingUp,   color: 'text-primary',      bg: 'bg-primary/8' },
  review:   { label: 'Retenção',      icon: RotateCcw,    color: 'text-success',      bg: 'bg-success/8' },
  practice: { label: 'Consolidação',  icon: Brain,        color: 'text-warning',      bg: 'bg-warning/8' },
  revision: { label: 'Recuperação',   icon: AlertTriangle,color: 'text-destructive',  bg: 'bg-destructive/8' },
};

const PRIORITY_LABELS = {
  high:   { label: 'Alta prioridade',   dot: 'bg-destructive' },
  medium: { label: 'Média prioridade',  dot: 'bg-warning' },
  low:    { label: 'Baixa prioridade',  dot: 'bg-muted-foreground' },
};

export default function StrategicContext({ task }) {
  const strategy = STRATEGY_MAP[task.task_type] || STRATEGY_MAP.study;
  const StratIcon = strategy.icon;
  const priority = PRIORITY_LABELS[task.priority] || PRIORITY_LABELS.medium;

  return (
    <div className="space-y-3">
      {/* Strategy type */}
      <div className={cn('flex items-center gap-2.5 rounded-lg px-3 py-2.5', strategy.bg)}>
        <StratIcon className={cn('w-4 h-4 shrink-0', strategy.color)} />
        <div>
          <p className={cn('text-xs font-semibold', strategy.color)}>{strategy.label}</p>
          <p className="text-[10px] text-muted-foreground leading-snug">
            {task.task_type === 'study' && 'Esta tarefa avança sua cobertura do edital.'}
            {task.task_type === 'review' && 'Esta tarefa reforça o que você já estudou.'}
            {task.task_type === 'practice' && 'Esta tarefa consolida domínio com prática.'}
          </p>
        </div>
      </div>

      {/* Reason */}
      {task.reason && (
        <div className="border border-border/40 rounded-lg px-3 py-2.5">
          <p className="text-[10px] text-muted-foreground uppercase tracking-wider mb-1 font-semibold">
            Selecionada pelo sistema porque
          </p>
          <p className="text-xs text-muted-foreground leading-relaxed">{task.reason}</p>
        </div>
      )}

      {/* Priority indicator */}
      <div className="flex items-center gap-2">
        <span className={cn('w-1.5 h-1.5 rounded-full shrink-0', priority.dot)} />
        <span className="text-[10px] text-muted-foreground">{priority.label}</span>
        {task.cognitive_load && (
          <>
            <span className="text-muted-foreground/30">·</span>
            <span className="text-[10px] text-muted-foreground capitalize">
              Carga cognitiva {task.cognitive_load === 'high' ? 'alta' : task.cognitive_load === 'medium' ? 'moderada' : 'leve'}
            </span>
          </>
        )}
      </div>
    </div>
  );
}