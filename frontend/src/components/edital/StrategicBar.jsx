import { cn } from '@/lib/utils';

// A slim dual-segment bar: mastery (solid) + retention (ghost)
export default function StrategicBar({ mastery = 0, retention = 0, priority = 0, showLabels = false }) {
  return (
    <div className="space-y-1.5">
      {showLabels && (
        <div className="flex items-center justify-between text-[10px] text-muted-foreground">
          <span>Domínio</span>
          <span className="tabular-nums">{mastery}%</span>
        </div>
      )}
      {/* Mastery bar */}
      <div className="relative h-1.5 rounded-full bg-border/60 overflow-hidden">
        <div
          className={cn(
            'absolute inset-y-0 left-0 rounded-full transition-all duration-700',
            mastery >= 80 ? 'bg-success' :
            mastery >= 50 ? 'bg-primary' :
            mastery >= 25 ? 'bg-warning' :
            mastery > 0   ? 'bg-destructive/70' :
                            'bg-muted-foreground/20'
          )}
          style={{ width: `${mastery}%` }}
        />
        {/* Retention ghost overlay */}
        {retention > 0 && (
          <div
            className="absolute inset-y-0 left-0 rounded-full opacity-30"
            style={{
              width: `${retention}%`,
              background: 'hsl(var(--primary))',
            }}
          />
        )}
      </div>

      {/* Priority tick */}
      {priority > 0 && (
        <div className="relative h-0.5 bg-border/30 rounded-full overflow-hidden">
          <div
            className={cn(
              'absolute inset-y-0 left-0 rounded-full transition-all duration-700',
              priority >= 85 ? 'bg-destructive/60' :
              priority >= 70 ? 'bg-warning/60' :
                               'bg-muted-foreground/30'
            )}
            style={{ width: `${priority}%` }}
          />
        </div>
      )}
    </div>
  );
}