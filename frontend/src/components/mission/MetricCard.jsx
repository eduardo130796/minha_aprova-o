import { cn } from '@/lib/utils';

export default function MetricCard({ label, value, unit, icon: Icon, accent }) {
  return (
    <div className={cn(
      'rounded-lg border border-border/60 bg-card p-4 transition-colors',
      'hover:border-border'
    )}>
      <div className="flex items-center gap-2 mb-2">
        <div className={cn('w-6 h-6 rounded-md flex items-center justify-center', accent)}>
          <Icon className="w-3 h-3" />
        </div>
        <span className="text-xs text-muted-foreground font-medium">{label}</span>
      </div>
      <div className="flex items-baseline gap-1">
        <span className="text-xl font-bold text-foreground tabular-nums">{value}</span>
        {unit && <span className="text-xs text-muted-foreground">{unit}</span>}
      </div>
    </div>
  );
}