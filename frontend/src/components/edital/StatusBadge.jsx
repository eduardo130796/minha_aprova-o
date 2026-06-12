import { cn } from '@/lib/utils';

const STATUS_MAP = {
  'dominado':      { label: 'Dominado',      classes: 'bg-success/10 text-success border-success/20' },
  'em andamento':  { label: 'Em andamento',  classes: 'bg-primary/10 text-primary border-primary/20' },
  'revisando':     { label: 'Revisando',     classes: 'bg-warning/10 text-warning border-warning/20' },
  'não iniciado':  { label: 'Não iniciado',  classes: 'bg-muted text-muted-foreground border-border' },
  'crítico':       { label: 'Crítico',       classes: 'bg-destructive/10 text-destructive border-destructive/20' },
};

export default function StatusBadge({ status, size = 'sm' }) {
  const conf = STATUS_MAP[status] || STATUS_MAP['não iniciado'];
  return (
    <span className={cn(
      'inline-flex items-center gap-1 rounded-full border font-medium',
      size === 'sm' ? 'text-[10px] px-2 py-0.5' : 'text-xs px-2.5 py-1',
      conf.classes
    )}>
      <span className={cn('w-1.5 h-1.5 rounded-full', {
        'bg-success':           status === 'dominado',
        'bg-primary':           status === 'em andamento',
        'bg-warning':           status === 'revisando',
        'bg-muted-foreground':  status === 'não iniciado',
        'bg-destructive':       status === 'crítico',
      })} />
      {conf.label}
    </span>
  );
}