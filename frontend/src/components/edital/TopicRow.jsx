import StatusBadge from './StatusBadge';
import StrategicBar from './StrategicBar';
import { cn } from '@/lib/utils';
import { Flame } from 'lucide-react';

function PriorityDot({ value }) {
  const level = value >= 85 ? 'high' : value >= 70 ? 'mid' : 'low';
  return (
    <span className={cn(
      'inline-flex items-center gap-1 text-[10px] font-semibold tabular-nums',
      level === 'high' ? 'text-destructive' :
      level === 'mid'  ? 'text-warning' :
                         'text-muted-foreground/60'
    )}>
      {level === 'high' && <Flame className="w-2.5 h-2.5" />}
      {value}
    </span>
  );
}

export default function TopicRow({ topic, index }) {
  const isCritical = topic.status === 'crítico';
  const isDominated = topic.status === 'dominado';

  return (
    <div
      className={cn(
        'group flex items-start gap-3 py-3 px-3 rounded-lg transition-colors animate-fade-in',
        isCritical ? 'bg-destructive/5 hover:bg-destructive/8' : 'hover:bg-muted/50',
      )}
      style={{ animationDelay: `${index * 40}ms` }}
    >
      {/* Left: index line */}
      <div className="flex flex-col items-center gap-1 pt-0.5 shrink-0">
        <span className={cn(
          'text-[10px] font-bold tabular-nums w-4 text-center',
          isCritical ? 'text-destructive' :
          isDominated ? 'text-success' :
                        'text-muted-foreground/40'
        )}>
          {String(index + 1).padStart(2, '0')}
        </span>
      </div>

      {/* Main content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-2 mb-2">
          <p className={cn(
            'text-xs font-semibold leading-snug',
            isDominated ? 'text-muted-foreground line-through' :
            isCritical  ? 'text-foreground' :
                          'text-foreground'
          )}>
            {topic.name}
          </p>
          <StatusBadge status={topic.status} />
        </div>

        <StrategicBar
          mastery={topic.mastery_score}
          retention={topic.retention_score}
          priority={topic.strategic_priority}
        />

        <div className="flex items-center gap-4 mt-1.5">
          <span className="text-[10px] text-muted-foreground">
            Domínio <span className="font-semibold text-foreground tabular-nums">{topic.mastery_score}%</span>
          </span>
          <span className="text-[10px] text-muted-foreground">
            Retenção <span className="font-semibold text-foreground tabular-nums">{topic.retention_score}%</span>
          </span>
          <span className="text-[10px] text-muted-foreground ml-auto flex items-center gap-1">
            Prioridade <PriorityDot value={topic.strategic_priority} />
          </span>
        </div>
      </div>
    </div>
  );
}