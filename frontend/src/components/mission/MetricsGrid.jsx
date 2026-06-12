import { Shield, Brain, Target, AlertCircle } from 'lucide-react';
import MetricCard from './MetricCard';

export default function MetricsGrid({ metrics }) {
  if (!metrics) return null;

  const items = [
    {
      label: 'Cobertura',
      value: metrics.coverage,
      unit: '%',
      icon: Shield,
      accent: 'bg-primary/10 text-primary',
    },
    {
      label: 'Retenção',
      value: metrics.retention,
      unit: '%',
      icon: Brain,
      accent: 'bg-success/10 text-success',
    },
    {
      label: 'Domínio',
      value: metrics.mastery,
      unit: '%',
      icon: Target,
      accent: 'bg-warning/10 text-warning',
    },
    {
      label: 'Backlog',
      value: metrics.backlog,
      unit: 'itens',
      icon: AlertCircle,
      accent: 'bg-muted text-muted-foreground',
    },
  ];

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 animate-fade-in">
      {items.map((item) => (
        <MetricCard key={item.label} {...item} />
      ))}
    </div>
  );
}