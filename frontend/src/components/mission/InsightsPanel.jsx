import { Lightbulb } from 'lucide-react';

export default function InsightsPanel({ insights }) {
  if (!insights || insights.length === 0) return null;

  return (
    <div className="rounded-lg border border-border/60 bg-card p-4 animate-fade-in">
      <div className="flex items-center gap-2 mb-3">
        <Lightbulb className="w-3.5 h-3.5 text-warning" />
        <span className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
          Insights estratégicos
        </span>
      </div>
      <div className="space-y-2">
        {insights.map((insight, i) => (
          <p key={i} className="text-xs text-muted-foreground leading-relaxed pl-5 relative">
            <span className="absolute left-0 top-0 text-muted-foreground/30">—</span>
            {insight}
          </p>
        ))}
      </div>
    </div>
  );
}