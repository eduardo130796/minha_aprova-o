import { useNavigate } from 'react-router-dom';
import { CheckCircle2, ArrowRight, Plus, Zap } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

// Bonus/extra mission tasks
const BONUS_SUGGESTIONS = [
  { text: 'Revisão rápida de 10 questões adicionais', effort: 15 },
  { text: 'Mini reforço de retenção disponível', effort: 10 },
  { text: 'Você ainda tem energia cognitiva — avance mais um tópico', effort: 20 },
];

export default function CompletionScreen({
  task,
  tasks,
  completedCount,
  totalCount,
  missionComplete,
  onNext,
  onOpenExtraStudy,
}) {
  const navigate = useNavigate();
  const remaining = tasks.filter(t => !t.completed && t.id !== task?.id);
  const isAllDone = missionComplete || remaining.length === 0;

  return (
    <div className="max-w-md mx-auto flex flex-col items-center text-center pt-8 pb-20 sm:pb-8 animate-slide-up">
      {/* Icon */}
      <div className={cn(
        'w-16 h-16 rounded-2xl flex items-center justify-center mb-6',
        isAllDone ? 'bg-success/10' : 'bg-primary/10'
      )}>
        <CheckCircle2 className={cn('w-8 h-8', isAllDone ? 'text-success' : 'text-primary')} />
      </div>

      {/* Title */}
      <h2 className="text-xl font-bold text-foreground mb-1">
        {isAllDone ? 'Missão concluída' : 'Tarefa concluída'}
      </h2>
      <p className="text-sm text-muted-foreground mb-1">
        {task?.subject_name}
      </p>
      <p className="text-xs text-muted-foreground/60 mb-6">
        {task?.topic_name}
      </p>

      {/* Progress recap */}
      <div className="flex items-center gap-1.5 mb-8">
        {Array.from({ length: totalCount }).map((_, i) => (
          <div
            key={i}
            className={cn(
              'h-1.5 w-6 rounded-full transition-all',
              i < completedCount ? 'bg-success' : 'bg-border/50'
            )}
          />
        ))}
        <span className="text-[10px] text-muted-foreground ml-2 tabular-nums">
          {completedCount}/{totalCount}
        </span>
      </div>

      {/* Bonus suggestions — only when all done */}
      {isAllDone && (
        <div className="w-full mb-6 space-y-2">
          <p className="text-[10px] text-muted-foreground uppercase tracking-wider font-semibold mb-3">
            Missões extras disponíveis
          </p>
          {BONUS_SUGGESTIONS.map((s, i) => (
            <div
              key={i}
              className="flex items-center justify-between gap-3 rounded-lg border border-border/60 bg-card px-3 py-2.5 text-left cursor-default"
            >
              <div className="flex items-center gap-2">
                <Zap className="w-3 h-3 text-warning shrink-0" />
                <span className="text-xs text-muted-foreground">{s.text}</span>
              </div>
              <span className="text-[10px] text-muted-foreground shrink-0">{s.effort}min</span>
            </div>
          ))}
        </div>
      )}

      {/* Actions */}
      <div className="flex flex-col gap-2 w-full">
        {!isAllDone && (
          <Button className="w-full gap-2" onClick={onNext}>
            Próxima tarefa
            <ArrowRight className="w-3.5 h-3.5" />
          </Button>
        )}

        <Button
          variant="outline"
          className="w-full gap-2"
          onClick={onOpenExtraStudy}
        >
          <Plus className="w-3.5 h-3.5" />
          Registrar estudo extra
        </Button>

        <Button
          variant="ghost"
          className="w-full text-muted-foreground"
          onClick={() => navigate('/')}
        >
          Voltar à missão
        </Button>
      </div>
    </div>
  );
}