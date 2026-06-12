import { useNavigate } from 'react-router-dom';
import { ArrowRight, Zap } from 'lucide-react';
import { Button } from '@/components/ui/button';

export default function NextTaskBanner({ nextTask }) {
  const navigate = useNavigate();

  if (!nextTask) {
    return (
      <div className="rounded-lg border border-success/20 bg-success/5 p-5 text-center animate-slide-up">
        <p className="text-sm font-semibold text-foreground mb-1">Missão concluída</p>
        <p className="text-xs text-muted-foreground">Todas as tarefas do dia foram executadas. Descanse.</p>
      </div>
    );
  }

  return (
    <div className="rounded-lg border border-primary/20 bg-primary/5 p-4 sm:p-5 animate-slide-up">
      <div className="flex items-center justify-between gap-4">
        <div className="min-w-0">
          <div className="flex items-center gap-1.5 mb-1">
            <Zap className="w-3 h-3 text-primary" />
            <span className="text-[10px] font-semibold uppercase tracking-wider text-primary">
              Próxima tarefa
            </span>
          </div>
          <p className="text-sm font-semibold text-foreground truncate">{nextTask.subject_name}</p>
          <p className="text-xs text-muted-foreground">{nextTask.topic_name}</p>
        </div>
        <Button
          size="sm"
          onClick={() => navigate(`/focus?taskId=${nextTask.id}`)}
          className="shrink-0 gap-1.5"
        >
          Iniciar
          <ArrowRight className="w-3.5 h-3.5" />
        </Button>
      </div>
    </div>
  );
}