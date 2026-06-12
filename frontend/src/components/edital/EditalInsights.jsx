import { cn } from '@/lib/utils';
import { Flame, TrendingUp, AlertCircle, Zap } from 'lucide-react';

function InsightCard({ icon: Icon, label, title, description, accent }) {
  return (
    <div className={cn(
      'rounded-lg border p-4 flex gap-3 items-start',
      accent
    )}>
      <div className={cn('w-7 h-7 rounded-md flex items-center justify-center shrink-0 mt-0.5',
        accent.includes('destructive') ? 'bg-destructive/10 text-destructive' :
        accent.includes('success')     ? 'bg-success/10 text-success' :
        accent.includes('warning')     ? 'bg-warning/10 text-warning' :
                                         'bg-primary/10 text-primary'
      )}>
        <Icon className="w-3.5 h-3.5" />
      </div>
      <div className="min-w-0">
        <p className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground mb-0.5">{label}</p>
        <p className="text-sm font-semibold text-foreground leading-snug">{title}</p>
        {description && (
          <p className="text-xs text-muted-foreground mt-0.5 leading-relaxed">{description}</p>
        )}
      </div>
    </div>
  );
}

export default function EditalInsights({ subjects }) {
  if (!subjects || subjects.length === 0) return null;

  // Most critical
  const criticals = subjects
    .filter(s => s.isCritical)
    .sort((a, b) => a.mastery - b.mastery)
    .slice(0, 1);

  // Near domination
  const nearDom = subjects
    .filter(s => s.nearDomination)
    .sort((a, b) => b.mastery - a.mastery)
    .slice(0, 1);

  // Worst retention
  const worstRetention = [...subjects]
    .sort((a, b) => a.retention - b.retention)
    .slice(0, 1);

  // Highest mastery
  const bestMastery = [...subjects]
    .sort((a, b) => b.mastery - a.mastery)
    .slice(0, 1);

  const cards = [
    criticals[0] && {
      icon: Flame,
      label: 'Gargalo crítico',
      title: criticals[0].name,
      description: `Domínio de ${criticals[0].mastery}% — exige atenção imediata para não comprometer o resultado.`,
      accent: 'border-destructive/20 bg-destructive/5',
    },
    worstRetention[0] && {
      icon: AlertCircle,
      label: 'Menor retenção',
      title: worstRetention[0].name,
      description: `Retenção de ${worstRetention[0].retention}% — revise antes que o conhecimento se perca.`,
      accent: 'border-warning/20 bg-warning/5',
    },
    nearDom[0] && {
      icon: TrendingUp,
      label: 'Próximo do domínio',
      title: nearDom[0].name,
      description: `Domínio em ${nearDom[0].mastery}% — mais algumas sessões para completar.`,
      accent: 'border-success/20 bg-success/5',
    },
    bestMastery[0] && {
      icon: Zap,
      label: 'Maior avanço',
      title: bestMastery[0].name,
      description: `Domínio de ${bestMastery[0].mastery}% — ponto forte da sua preparação.`,
      accent: 'border-primary/20 bg-primary/5',
    },
  ].filter(Boolean);

  return (
    <div className="animate-fade-in">
      <p className="text-[10px] font-semibold uppercase tracking-widest text-muted-foreground/70 mb-3">
        Inteligência estratégica
      </p>
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        {cards.map((c, i) => (
          <InsightCard key={i} {...c} />
        ))}
      </div>
    </div>
  );
}