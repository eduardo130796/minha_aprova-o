import { useState, useMemo } from 'react';
import { useEdital } from '../hooks/useEdital';
import { applyFilter } from '../adapters/editalAdapter';
import EditalHero from '../components/edital/EditalHero';
import EditalFilters from '../components/edital/EditalFilters';
import SubjectCard from '../components/edital/SubjectCard';
import EditalInsights from '../components/edital/EditalInsights';
import EditalSkeleton from '../components/edital/EditalSkeleton';

export default function Edital() {
  const { subjects, hero, isLoading } = useEdital();
  const [filter, setFilter] = useState('all');
  const [sort, setSort] = useState('priority');

  const filtered = useMemo(() => {
    const base = applyFilter(subjects, filter);
    return [...base].sort((a, b) => {
      if (sort === 'priority') {
        const pa = a.topics.reduce((s, t) => s + t.strategic_priority, 0) / (a.topics.length || 1);
        const pb = b.topics.reduce((s, t) => s + t.strategic_priority, 0) / (b.topics.length || 1);
        return pb - pa;
      }
      if (sort === 'mastery') return a.mastery - b.mastery;
      if (sort === 'progress') return b.progress - a.progress;
      return 0;
    });
  }, [subjects, filter, sort]);

  const criticalSubjects = subjects.filter(s => s.isCritical);

  if (isLoading) return <EditalSkeleton />;

  return (
    <div className="space-y-8 pb-20 sm:pb-8">

      {/* Page title */}
      <div className="animate-fade-in">
        <div className="flex items-end justify-between mb-1">
          <div>
            <p className="text-[10px] font-semibold uppercase tracking-widest text-muted-foreground/70 mb-1">
              Mapa estratégico
            </p>
            <h1 className="text-2xl sm:text-3xl font-bold text-foreground tracking-tight">
              Edital
            </h1>
          </div>

          {/* Sort */}
          <div className="flex items-center gap-1.5">
            <span className="text-[10px] text-muted-foreground font-medium hidden sm:inline">Ordenar por</span>
            <select
              value={sort}
              onChange={e => setSort(e.target.value)}
              className="text-xs bg-card border border-border rounded-md px-2 py-1.5 text-foreground appearance-none focus:outline-none focus:ring-1 focus:ring-ring cursor-pointer"
            >
              <option value="priority">Prioridade</option>
              <option value="mastery">Domínio</option>
              <option value="progress">Progresso</option>
            </select>
          </div>
        </div>
      </div>

      {/* Hero */}
      <EditalHero hero={hero} />

      {/* Insights */}
      <EditalInsights subjects={subjects} />

      {/* Filters */}
      <div className="space-y-3">
        <p className="text-[10px] font-semibold uppercase tracking-widest text-muted-foreground/70">
          Mapa de matérias
        </p>
        <EditalFilters active={filter} onChange={setFilter} />
      </div>

      {/* Subject cards */}
      <div className="space-y-3">
        {filtered.length === 0 ? (
          <div className="rounded-xl border border-border/60 bg-card p-12 text-center animate-fade-in">
            <p className="text-sm font-medium text-foreground mb-1">Nenhuma matéria encontrada</p>
            <p className="text-xs text-muted-foreground">Ajuste os filtros para ver outros tópicos.</p>
          </div>
        ) : (
          filtered.map((subject, i) => (
            <SubjectCard
              key={subject.id}
              subject={subject}
              defaultOpen={i === 0 && criticalSubjects.length > 0 && subject.isCritical}
            />
          ))
        )}
      </div>

      {/* Bottom context */}
      {filtered.length > 0 && (
        <p className="text-center text-[11px] text-muted-foreground/50 py-4 animate-fade-in">
          {filtered.length} matéria{filtered.length !== 1 ? 's' : ''} · {filtered.reduce((s, sub) => s + sub.topics.length, 0)} tópicos
        </p>
      )}
    </div>
  );
}