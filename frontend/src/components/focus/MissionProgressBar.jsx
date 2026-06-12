import { cn } from '@/lib/utils';

export default function MissionProgressBar({ completedCount, totalCount, currentIndex }) {
  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between text-[10px] text-muted-foreground">
        <span className="font-semibold uppercase tracking-wider">Progresso da missão</span>
        <span className="tabular-nums font-medium">
          {completedCount} de {totalCount} concluídas
        </span>
      </div>
      <div className="flex items-center gap-1">
        {Array.from({ length: totalCount }).map((_, i) => (
          <div
            key={i}
            className={cn(
              'h-1 flex-1 rounded-full transition-all duration-500',
              i < completedCount
                ? 'bg-success'
                : i === currentIndex
                  ? 'bg-primary animate-pulse'
                  : 'bg-border/60'
            )}
          />
        ))}
      </div>
    </div>
  );
}