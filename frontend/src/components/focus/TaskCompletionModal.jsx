import { useState, useEffect } from 'react';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogFooter,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useTaskCompletion } from '@/hooks/useTaskCompletion';
import { AlertCircle, Clock, Hash, CheckCircle2 } from 'lucide-react';
import { cn } from '@/lib/utils';

export default function TaskCompletionModal({ isOpen, onClose, task, onSuccess }) {
  const [formData, setFormData] = useState({
    total_questions: '',
    correct_answers: '',
    duration_minutes: '',
    notes: ''
  });

  const [errors, setErrors] = useState({});
  const completion = useTaskCompletion();

  // Reset form when task changes
  useEffect(() => {
    if (task) {
      setFormData({
        total_questions: task.questions || 0,
        correct_answers: '',
        duration_minutes: task.estimated_effort || '',
        notes: ''
      });
      setErrors({});
    }
  }, [task, isOpen]);

  const validate = () => {
    const newErrors = {};
    const total = Number(formData.total_questions);
    const correct = Number(formData.correct_answers);
    const time = Number(formData.duration_minutes);

    if (isNaN(total) || total <= 0) {
      newErrors.total_questions = 'Informe a quantidade de questões.';
    }
    if (isNaN(correct) || correct < 0) {
      newErrors.correct_answers = 'Informe os acertos.';
    } else if (correct > total) {
      newErrors.correct_answers = 'Acertos não podem ser maiores que o total.';
    }
    if (isNaN(time) || time <= 0) {
      newErrors.duration_minutes = 'Informe o tempo estudado.';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!validate()) return;

    const payload = {
      topic_id: task.topic_id,
      total_questions: Number(formData.total_questions),
      correct_answers: Number(formData.correct_answers),
      study_type: task.task_type || 'practice',
      duration_minutes: Number(formData.duration_minutes),
      notes: formData.notes
    };

    completion.mutate({ taskId: task.id, sessionData: payload }, {
      onSuccess: () => {
        onSuccess();
        onClose();
      }
    });
  };

  return (
    <Dialog open={isOpen} onOpenChange={(open) => !completion.isPending && !open && onClose()}>
      <DialogContent className="sm:max-w-[440px] overflow-hidden p-0 border-none shadow-2xl bg-background/95 backdrop-blur-xl">
        <form onSubmit={handleSubmit}>
          <div className="p-6 pb-4">
            <DialogHeader className="mb-6">
              <div className="flex items-center gap-2 mb-1">
                <div className="p-1.5 rounded-md bg-primary/10 text-primary">
                  <CheckCircle2 className="w-4 h-4" />
                </div>
                <DialogTitle className="text-xl font-bold tracking-tight">Finalizar Tarefa</DialogTitle>
              </div>
              <DialogDescription className="text-left text-muted-foreground">
                Registre os detalhes da sua sessão para atualizar seu progresso.
              </DialogDescription>
            </DialogHeader>

            <div className="space-y-5">
              {/* Row 1: Questions */}
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="total_questions" className="text-[11px] font-bold uppercase tracking-wider text-muted-foreground/70">
                    Questões Resolvidas
                  </Label>
                  <div className="relative">
                    <Hash className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground/50" />
                    <Input
                      id="total_questions"
                      type="number"
                      placeholder="0"
                      className={cn("pl-9 h-11 bg-muted/30 border-muted-foreground/10 focus:border-primary/30 focus:ring-0 transition-all", errors.total_questions && "border-destructive/50 bg-destructive/5")}
                      value={formData.total_questions}
                      onChange={(e) => setFormData({ ...formData, total_questions: e.target.value })}
                    />
                  </div>
                  {errors.total_questions && (
                    <p className="text-[10px] text-destructive flex items-center gap-1">
                      <AlertCircle className="w-3 h-3" /> {errors.total_questions}
                    </p>
                  )}
                </div>

                <div className="space-y-2">
                  <Label htmlFor="correct_answers" className="text-[11px] font-bold uppercase tracking-wider text-muted-foreground/70">
                    Acertos
                  </Label>
                  <div className="relative">
                    <CheckCircle2 className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground/50" />
                    <Input
                      id="correct_answers"
                      type="number"
                      placeholder="0"
                      className={cn("pl-9 h-11 bg-muted/30 border-muted-foreground/10 focus:border-primary/30 focus:ring-0 transition-all", errors.correct_answers && "border-destructive/50 bg-destructive/5")}
                      value={formData.correct_answers}
                      onChange={(e) => setFormData({ ...formData, correct_answers: e.target.value })}
                    />
                  </div>
                  {errors.correct_answers && (
                    <p className="text-[10px] text-destructive flex items-center gap-1">
                      <AlertCircle className="w-3 h-3" /> {errors.correct_answers}
                    </p>
                  )}
                </div>
              </div>

              {/* Row 2: Duration */}
              <div className="space-y-2">
                <Label htmlFor="duration" className="text-[11px] font-bold uppercase tracking-wider text-muted-foreground/70">
                  Tempo Estudado (minutos)
                </Label>
                <div className="relative">
                  <Clock className="absolute left-3 top-2.5 h-4 w-4 text-muted-foreground/50" />
                  <Input
                    id="duration"
                    type="number"
                    placeholder="Tempo em minutos"
                    className={cn("pl-9 h-11 bg-muted/30 border-muted-foreground/10 focus:border-primary/30 focus:ring-0 transition-all", errors.duration_minutes && "border-destructive/50 bg-destructive/5")}
                    value={formData.duration_minutes}
                    onChange={(e) => setFormData({ ...formData, duration_minutes: e.target.value })}
                  />
                </div>
                {errors.duration_minutes && (
                  <p className="text-[10px] text-destructive flex items-center gap-1">
                    <AlertCircle className="w-3 h-3" /> {errors.duration_minutes}
                  </p>
                )}
              </div>

              {/* Row 3: Notes */}
              <div className="space-y-2">
                <Label htmlFor="notes" className="text-[11px] font-bold uppercase tracking-wider text-muted-foreground/70">
                  Observações (Opcional)
                </Label>
                <Textarea
                  id="notes"
                  placeholder="Ex: Tive dificuldade com interpretação..."
                  className="min-h-[80px] bg-muted/30 border-muted-foreground/10 focus:border-primary/30 focus:ring-0 resize-none transition-all"
                  value={formData.notes}
                  onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                />
              </div>
            </div>
          </div>

          <DialogFooter className="p-6 bg-muted/20 border-t border-border/50">
            <div className="flex w-full gap-3">
              <Button
                type="button"
                variant="ghost"
                className="flex-1 h-11 text-xs font-medium"
                onClick={onClose}
                disabled={completion.isPending}
              >
                Cancelar
              </Button>
              <Button
                type="submit"
                className="flex-[2] h-11 text-xs font-bold"
                disabled={completion.isPending}
              >
                {completion.isPending ? "Salvando..." : "Confirmar e Concluir"}
              </Button>
            </div>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
