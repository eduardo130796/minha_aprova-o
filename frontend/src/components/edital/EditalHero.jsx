import { cn } from '@/lib/utils';

function HeroStat({ label, value, unit, accent, size = 'normal' }) {
  return (
    <div className="flex flex-col gap-1">
      <span className="text-[10px] font-semibold uppercase tracking-widest text-muted-foreground/70">
        {label}
      </span>
      <div className={cn('flex items-baseline gap-1', size === 'large' ? 'mt-0.5' : '')}>
        <span className={cn(
          'font-bold tabular-nums tracking-tight',
          size === 'large' ? 'text-4xl sm:text-5xl' : 'text-2xl',
          accent
        )}>
          {value}
        </span>
        {unit && (
          <span className="text-sm text-muted-foreground font-medium">{unit}</span>
        )}
      </div>
    </div>
  );
}

function CoverageRing({ value }) {
  const radius = 54;
  const circ = 2 * Math.PI * radius;
  const dash = (value / 100) * circ;

  return (
    <div className="relative flex items-center justify-center">
      <svg width="140" height="140" className="-rotate-90">
        <circle cx="70" cy="70" r={radius} fill="none" stroke="hsl(var(--border))" strokeWidth="7" />
        <circle
          cx="70" cy="70" r={radius} fill="none"
          stroke="hsl(var(--primary))" strokeWidth="7"
          strokeLinecap="round"
          strokeDasharray={`${dash} ${circ}`}
          style={{ transition: 'stroke-dasharray 1s ease' }}
        />
      </svg>
      <div className="absolute flex flex-col items-center">
        <span className="text-3xl font-bold text-foreground tabular-nums">{value}<span className="text-base font-normal text-muted-foreground">%</span></span>
        <span className="text-[10px] uppercase tracking-wider text-muted-foreground font-semibold mt-0.5">cobertura</span>
      </div>
    </div>
  );
}

export default function EditalHero({ hero }) {
  if (!hero) return null;

  return (
    <div className="rounded-xl border border-border/60 bg-card overflow-hidden animate-fade-in">
      {/* Top accent line */}
      <div className="h-px bg-gradient-to-r from-transparent via-primary/60 to-transparent" />

      <div className="p-6 sm:p-8">
        <div className="flex flex-col sm:flex-row items-start sm:items-center gap-8">
          {/* Ring */}
          <div className="shrink-0 mx-auto sm:mx-0">
            <CoverageRing value={hero.coverage} />
          </div>

          {/* Stats grid */}
          <div className="flex-1 grid grid-cols-2 sm:grid-cols-4 gap-x-8 gap-y-5 w-full">
            <HeroStat
              label="Retenção média"
              value={hero.retention}
              unit="%"
              accent="text-foreground"
              size="large"
            />
            <HeroStat
              label="Domínio médio"
              value={hero.mastery}
              unit="%"
              accent="text-foreground"
              size="large"
            />
            <HeroStat
              label="Tópicos dominados"
              value={hero.dominated}
              unit={`/${hero.totalTopics}`}
              accent="text-success"
            />
            <HeroStat
              label="Tópicos críticos"
              value={hero.critical}
              accent="text-destructive"
            />
            <HeroStat
              label="Não iniciados"
              value={hero.notStarted}
              accent="text-muted-foreground"
            />
            <HeroStat
              label="Em progresso"
              value={hero.inProgress}
              accent="text-warning"
            />
            <HeroStat
              label="Matérias"
              value={hero.totalSubjects}
              accent="text-foreground"
            />
            <HeroStat
              label="Total de tópicos"
              value={hero.totalTopics}
              accent="text-foreground"
            />
          </div>
        </div>
      </div>
    </div>
  );
}