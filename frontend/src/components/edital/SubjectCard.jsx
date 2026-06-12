import { useState } from 'react';
import { ChevronDown, Flame, TrendingUp } from 'lucide-react';
import { cn } from '@/lib/utils';
import TopicRow from './TopicRow';

const LEVEL_CONFIG = {
  essencial:     { label: 'Essencial',     color: 'text-destructive',      bg: 'bg-destructive/8 border-destructive/20' },
  importante:    { label: 'Importante',    color: 'text-warning',          bg: 'bg-warning/8 border-warning/20' },
  complementar:  { label: 'Complementar',  color: 'text-muted-foreground', bg: 'bg-muted border-border' },
};

function MiniBar({ value, color }) {
  return (
    <div className="relative h-1 w-16 rounded-full bg-border/50 overflow-hidden">
      <div
        className={cn('absolute inset-y-0 left-0 rounded-full transition-all duration-700', color)}
        style={{ width: `${value}%` }}
      />
    </div>
  );
}

function HeatIndicator({ mastery }) {
  const heat = mastery >= 80 ? 4 : mastery >= 60 ? 3 : mastery >= 35 ? 2 : mastery > 0 ? 1 : 0;
  return (
    <div className="flex items-end gap-0.5 h-4">
      {[1, 2, 3, 4].map(l => (
        <div
          key={l}
          className={cn(
            'w-1 rounded-sm transition-all duration-500',
            l <= heat ? 'bg-primary' : 'bg-border',
          )}
          style={{ height: `${l * 25}%` }}
        />
      ))}
    </div>
  );
}

export default function SubjectCard({ subject, defaultOpen = false }) {
  const [open, setOpen] = useState(defaultOpen);
  const lvl = LEVEL_CONFIG[subject.strategicLevel] || LEVEL_CONFIG.complementar;
  const isCritical = subject.isCritical;
  const nearDom = subject.nearDomination;

  return (
    <div className={cn(
      'rounded-xl border bg-card transition-all duration-300 overflow-hidden animate-fade-in',
      isCritical ? 'border-destructive/30' : open ? 'border-primary/20' : 'border-border/60',
    )}>
      {/* Header */}
      <button
        onClick={() => setOpen(o => !o)}
        className="w-full flex items-start gap-4 p-5 text-left hover:bg-muted/30 transition-colors"
      >
        {/* Left col */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-2 flex-wrap">
            <span className={cn('text-[10px] font-semibold uppercase tracking-wider rounded-full border px-2 py-0.5', lvl.bg, lvl.color)}>
              {lvl.label}
            </span>
            {isCritical && (
              <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-destructive">
                <Flame className="w-2.5 h-2.5" /> Atenção necessária
              </span>
            )}
            {nearDom && !isCritical && (
              <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-success">
                <TrendingUp className="w-2.5 h-2.5" /> Próximo do domínio
              </span>
            )}
          </div>

          <h3 className="text-sm font-bold text-foreground mb-3">{subject.name}</h3>

          {/* Metrics row */}
          <div className="flex items-center gap-5 flex-wrap">
            <div className="flex flex-col gap-1">
              <div className="flex items-center gap-2">
                <span className="text-[10px] text-muted-foreground w-14">Progresso</span>
                <MiniBar value={subject.progress} color={
                  subject.progress >= 70 ? 'bg-success' :
                  subject.progress >= 40 ? 'bg-primary' : 'bg-warning'
                } />
                <span className="text-[10px] font-semibold tabular-nums text-foreground">{subject.progress}%</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-[10px] text-muted-foreground w-14">Domínio</span>
                <MiniBar value={subject.mastery} color={
                  subject.mastery >= 70 ? 'bg-success' :
                  subject.mastery >= 40 ? 'bg-primary' : 'bg-destructive/60'
                } />
                <span className="text-[10px] font-semibold tabular-nums text-foreground">{subject.mastery}%</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="text-[10px] text-muted-foreground w-14">Retenção</span>
                <MiniBar value={subject.retention} color="bg-primary/60" />
                <span className="text-[10px] font-semibold tabular-nums text-foreground">{subject.retention}%</span>
              </div>
            </div>

            <div className="ml-auto flex items-center gap-4 shrink-0">
              <div className="text-right hidden sm:block">
                <p className="text-[10px] text-muted-foreground">Tópicos</p>
                <p className="text-xs font-bold tabular-nums text-foreground">
                  {subject.dominatedCount}/{subject.topicsCount}
                  <span className="text-muted-foreground font-normal ml-0.5">dom.</span>
                </p>
              </div>
              <HeatIndicator mastery={subject.mastery} />
            </div>
          </div>
        </div>

        {/* Chevron */}
        <ChevronDown className={cn(
          'w-4 h-4 text-muted-foreground shrink-0 mt-1 transition-transform duration-300',
          open && 'rotate-180'
        )} />
      </button>

      {/* Topics */}
      {open && (
        <div className="border-t border-border/40 px-2 py-2 space-y-0.5">
          {subject.topics.length === 0 ? (
            <p className="text-xs text-muted-foreground text-center py-6">Nenhum tópico encontrado com este filtro.</p>
          ) : (
            subject.topics.map((topic, i) => (
              <TopicRow key={topic.id} topic={topic} index={i} />
            ))
          )}
        </div>
      )}
    </div>
  );
}