import { useState, useEffect, useRef } from 'react';
import { Play, Pause, RotateCcw } from 'lucide-react';
import { cn } from '@/lib/utils';

function fmt(s) {
  const m = Math.floor(s / 60).toString().padStart(2, '0');
  const sec = (s % 60).toString().padStart(2, '0');
  return `${m}:${sec}`;
}

export default function FocusTimer({ estimatedMinutes }) {
  const [running, setRunning] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const ref = useRef(null);

  useEffect(() => {
    if (running) {
      ref.current = setInterval(() => setElapsed(e => e + 1), 1000);
    } else {
      clearInterval(ref.current);
    }
    return () => clearInterval(ref.current);
  }, [running]);

  const target = (estimatedMinutes || 30) * 60;
  const pct = Math.min((elapsed / target) * 100, 100);
  const overTime = elapsed > target;

  return (
    <div className="flex flex-col items-center gap-3">
      {/* Ring */}
      <div className="relative w-20 h-20">
        <svg className="w-20 h-20 -rotate-90" viewBox="0 0 80 80">
          <circle cx="40" cy="40" r="34" fill="none" stroke="hsl(var(--border))" strokeWidth="3" />
          <circle
            cx="40" cy="40" r="34" fill="none"
            stroke={overTime ? 'hsl(var(--warning))' : 'hsl(var(--primary))'}
            strokeWidth="3" strokeLinecap="round"
            strokeDasharray={`${(pct / 100) * 213.6} 213.6`}
            style={{ transition: 'stroke-dasharray 0.5s ease' }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className={cn(
            'text-sm font-bold tabular-nums tracking-tight',
            overTime ? 'text-warning' : 'text-foreground'
          )}>
            {fmt(elapsed)}
          </span>
        </div>
      </div>

      {/* Controls */}
      <div className="flex items-center gap-2">
        <button
          onClick={() => setRunning(r => !r)}
          className={cn(
            'flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium transition-all',
            running
              ? 'bg-muted text-muted-foreground hover:bg-muted/80'
              : 'bg-primary text-primary-foreground hover:bg-primary/90'
          )}
        >
          {running ? <Pause className="w-3 h-3" /> : <Play className="w-3 h-3" />}
          {running ? 'Pausar' : 'Iniciar'}
        </button>
        {elapsed > 0 && (
          <button
            onClick={() => { setElapsed(0); setRunning(false); }}
            className="p-1.5 rounded-full text-muted-foreground hover:text-foreground hover:bg-muted transition-colors"
          >
            <RotateCcw className="w-3 h-3" />
          </button>
        )}
      </div>

      {estimatedMinutes && (
        <p className="text-[10px] text-muted-foreground/60">
          Meta: {estimatedMinutes}min
        </p>
      )}
    </div>
  );
}