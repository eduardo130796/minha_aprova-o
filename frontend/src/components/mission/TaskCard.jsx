import { useNavigate } from 'react-router-dom';
import { CheckCircle2, ArrowRight, Clock, BookOpen, RotateCcw, Zap, Star } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { cn } from '@/lib/utils';

const TYPE_CONFIG = {
  study: { label: 'Estudo', icon: BookOpen, color: 'text-primary' },
  review: { label: 'Revisão', icon: RotateCcw, color: 'text-success' },
  practice: { label: 'Prática', icon: Zap, color: 'text-warning' },
};

const PRIORITY_CONFIG = {
  high: 'border-l-primary',
  medium: 'border-l-warning',
  low: 'border-l-muted-foreground/30',
};

const LOAD_LABELS = {
  low: 'Leve',
  medium: 'Moderado',
  high: 'Intenso',
};

export default function TaskCard({ task, index }) {
  const navigate = useNavigate();
  const typeConf = TYPE_CONFIG[task.task_type] || TYPE_CONFIG.study;
  const TypeIcon = typeConf.icon;

  const handleClick = () => {
    if (!task.completed) {
      navigate(`/focus?taskId=${task.id}`);
    }
  };

  return (
    <div
      onClick={handleClick}
      className={cn(
        'group relative rounded-lg border bg-card p-4 transition-all border-l-[3px]',
        task.is_bonus
          ? 'border-l-amber-400 bg-amber-50/5 hover:bg-amber-50/10'
          : PRIORITY_CONFIG[task.priority] || PRIORITY_CONFIG.medium,
        task.completed
          ? 'opacity-50 cursor-default'
          : 'cursor-pointer hover:bg-accent/30 hover:border-border'
      )}
      style={{ animationDelay: `${index * 80}ms` }}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1.5">
            <TypeIcon className={cn('w-3.5 h-3.5 shrink-0', typeConf.color)} />
            <span className="text-[10px] font-medium uppercase tracking-wider text-muted-foreground">
              {typeConf.label}
            </span>
            {task.cognitive_load && (
              <Badge variant="outline" className="text-[10px] px-1.5 py-0 h-4 font-normal">
                {LOAD_LABELS[task.cognitive_load]}
              </Badge>
            )}
            {task.is_bonus && (
              <Badge className="text-[10px] px-1.5 py-0 h-4 font-semibold bg-amber-400/20 text-amber-400 border border-amber-400/30 gap-0.5">
                <Star className="w-2.5 h-2.5 fill-amber-400" />
                Bônus
              </Badge>
            )}
          </div>

          <h3 className={cn(
            'text-sm font-semibold text-foreground mb-0.5',
            task.completed && 'line-through'
          )}>
            {task.subject_name}
          </h3>
          <p className="text-xs text-muted-foreground mb-2">{task.topic_name}</p>

          <div className="flex items-center gap-3 text-[11px] text-muted-foreground">
            <span className="flex items-center gap-1">
              <Clock className="w-3 h-3" />
              {task.estimated_effort}min
            </span>
            <span>{task.questions} questões</span>
          </div>

          {task.reason && (
            <p className="mt-2 text-[11px] text-muted-foreground/70 leading-relaxed">
              {task.reason}
            </p>
          )}
        </div>

        <div className="shrink-0 pt-1">
          {task.completed ? (
            <CheckCircle2 className="w-5 h-5 text-success" />
          ) : (
            <ArrowRight className="w-4 h-4 text-muted-foreground/40 group-hover:text-foreground transition-colors" />
          )}
        </div>
      </div>
    </div>
  );
}