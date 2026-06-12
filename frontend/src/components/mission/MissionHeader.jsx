import { Sparkles } from 'lucide-react';
import { Progress } from '@/components/ui/progress';

export default function MissionHeader({ mission, progress, completedCount, totalCount }) {
  const today = new Date();
  const dateStr = today.toLocaleDateString('pt-BR', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
  });

  return (
    <div className="animate-fade-in">
      <p className="text-xs text-muted-foreground font-medium uppercase tracking-wider mb-1">
        {dateStr}
      </p>
      <h1 className="text-2xl sm:text-3xl font-bold text-foreground tracking-tight mb-1">
        {mission?.headline || 'Preparando sua missão...'}
      </h1>
      {mission?.focus && (
        <p className="text-sm text-muted-foreground mb-6">{mission.focus}</p>
      )}

      <div className="flex items-center gap-3 mb-2">
        <div className="flex-1">
          <Progress value={progress} className="h-1.5" />
        </div>
        <div className="flex items-center gap-1.5 text-xs text-muted-foreground shrink-0">
          <Sparkles className="w-3 h-3 text-primary" />
          <span className="font-medium">{completedCount}/{totalCount}</span>
        </div>
      </div>
    </div>
  );
}