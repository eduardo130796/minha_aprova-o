import { cn } from '@/lib/utils';
import { Flame, TrendingDown, ArrowUpCircle, CircleDashed, CheckCircle2, LayoutGrid } from 'lucide-react';

const FILTERS = [
  { id: 'all',          label: 'Todos',           icon: LayoutGrid },
  { id: 'critical',     label: 'Críticos',        icon: Flame },
  { id: 'high_priority',label: 'Alta prioridade', icon: ArrowUpCircle },
  { id: 'low_retention',label: 'Baixa retenção',  icon: TrendingDown },
  { id: 'not_started',  label: 'Não iniciados',   icon: CircleDashed },
  { id: 'dominated',    label: 'Dominados',        icon: CheckCircle2 },
];

export default function EditalFilters({ active, onChange }) {
  return (
    <div className="flex items-center gap-2 overflow-x-auto pb-1 scrollbar-none">
      {FILTERS.map(({ id, label, icon: Icon }) => {
        const isActive = active === id;
        return (
          <button
            key={id}
            onClick={() => onChange(id)}
            className={cn(
              'flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium whitespace-nowrap',
              'border transition-all duration-200',
              isActive
                ? 'bg-foreground text-background border-foreground'
                : 'bg-card text-muted-foreground border-border hover:border-foreground/30 hover:text-foreground'
            )}
          >
            <Icon className="w-3 h-3" />
            {label}
          </button>
        );
      })}
    </div>
  );
}