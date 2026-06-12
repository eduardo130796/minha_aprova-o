import { useMission } from '../hooks/useMission';
import { Shield, Brain, Target, TrendingUp, CheckCircle2 } from 'lucide-react';
import { Progress as ProgressBar } from '@/components/ui/progress';
import { cn } from '@/lib/utils';
import LoadingState from '../components/shared/LoadingState';

function StatBlock({ label, value, unit, icon: Icon, color, description }) {
  return (
    <div className="rounded-lg border border-border/60 bg-card p-5">
      <div className="flex items-center gap-2 mb-3">
        <div className={cn('w-7 h-7 rounded-md flex items-center justify-center', color)}>
          <Icon className="w-3.5 h-3.5" />
        </div>
        <span className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">{label}</span>
      </div>
      <div className="flex items-baseline gap-1 mb-2">
        <span className="text-3xl font-bold text-foreground tabular-nums">{value}</span>
        {unit && <span className="text-sm text-muted-foreground">{unit}</span>}
      </div>
      <ProgressBar value={typeof value === 'number' ? Math.min(value, 100) : 0} className="h-1 mb-2" />
      {description && (
        <p className="text-[11px] text-muted-foreground leading-relaxed">{description}</p>
      )}
    </div>
  );
}

export default function Progress() {
  const { metrics, tasks, completedCount, totalCount, progress, isLoading, insights } = useMission();

  if (isLoading) return <LoadingState message="Carregando progresso..." />;

  const totalEffort = tasks.reduce((sum, t) => sum + (t.estimated_effort || 0), 0);
  const completedEffort = tasks.filter(t => t.completed).reduce((sum, t) => sum + (t.estimated_effort || 0), 0);

  return (
    <div className="space-y-6 pb-20 sm:pb-8">
      <div className="animate-fade-in">
        <h1 className="text-2xl sm:text-3xl font-bold text-foreground tracking-tight mb-1">
          Progresso
        </h1>
        <p className="text-sm text-muted-foreground">Visão geral da sua evolução estratégica.</p>
      </div>

      {/* Today summary */}
      <div className="rounded-lg border border-border/60 bg-card p-5 animate-fade-in">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-success" />
            <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">Missão de hoje</span>
          </div>
          <span className="text-xs text-muted-foreground tabular-nums">{completedCount}/{totalCount} tarefas</span>
        </div>
        <ProgressBar value={progress} className="h-2 mb-2" />
        <div className="flex items-center justify-between text-[11px] text-muted-foreground">
          <span>{progress}% concluído</span>
          <span>{completedEffort} de {totalEffort} min estimados</span>
        </div>
      </div>

      {/* Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
        <StatBlock
          label="Cobertura do edital"
          value={metrics?.coverage || 0}
          unit="%"
          icon={Shield}
          color="bg-primary/10 text-primary"
          description="Percentual do conteúdo coberto. Quanto mais alto, mais preparado você está."
        />
        <StatBlock
          label="Retenção"
          value={metrics?.retention || 0}
          unit="%"
          icon={Brain}
          color="bg-success/10 text-success"
          description="Capacidade de lembrar o que já estudou. Revisões mantêm esse índice alto."
        />
        <StatBlock
          label="Domínio"
          value={metrics?.mastery || 0}
          unit="%"
          icon={Target}
          color="bg-warning/10 text-warning"
          description="Nível de profundidade nos tópicos estudados. Prática aumenta o domínio."
        />
        <StatBlock
          label="Evolução"
          value={progress}
          unit="%"
          icon={TrendingUp}
          color="bg-accent text-accent-foreground"
          description="Progresso da missão diária. Execute todas as tarefas para evoluir constantemente."
        />
      </div>

      {/* Insights */}
      {insights.length > 0 && (
        <div className="rounded-lg border border-border/60 bg-card p-5 animate-fade-in">
          <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-3">
            Análise estratégica
          </h3>
          <div className="space-y-3">
            {insights.map((insight, i) => (
              <div key={i} className="flex gap-3">
                <div className="w-5 h-5 rounded-full bg-primary/10 flex items-center justify-center shrink-0 mt-0.5">
                  <span className="text-[10px] font-bold text-primary">{i + 1}</span>
                </div>
                <p className="text-xs text-muted-foreground leading-relaxed">{insight}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}