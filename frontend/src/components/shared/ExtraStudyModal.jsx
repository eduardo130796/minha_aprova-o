import { useState } from 'react';
import { X, CheckCircle2, Loader2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

const STUDY_TYPES = [
  { id: 'practice', label: 'Questões' },
  { id: 'review',   label: 'Revisão' },
  { id: 'theory',   label: 'Teoria' },
  { id: 'simulado', label: 'Simulado' },
  { id: 'flashcard',label: 'Flashcards' },
  { id: 'reading',  label: 'Leitura' },
];

const SUBJECTS = [
  'Língua Portuguesa', 'Direito Constitucional', 'Direito Administrativo',
  'Raciocínio Lógico', 'Noções de Informática', 'Atualidades',
];

function FieldLabel({ children }) {
  return (
    <label className="block text-[10px] font-semibold uppercase tracking-wider text-muted-foreground mb-1.5">
      {children}
    </label>
  );
}

function Input({ className, ...props }) {
  return (
    <input
      className={cn(
        'w-full rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground',
        'placeholder:text-muted-foreground/50 focus:outline-none focus:ring-1 focus:ring-ring',
        'transition-colors',
        className
      )}
      {...props}
    />
  );
}

export default function ExtraStudyModal({ isOpen, onClose, onSave, isSaving, savedOk }) {
  const [form, setForm] = useState({
    study_type: 'practice',
    subject: '',
    topic: '',
    total_questions: '',
    correct_answers: '',
    duration_minutes: '',
    notes: '',
  });

  const set = (k, v) => setForm(f => ({ ...f, [k]: v }));

  const handleSubmit = (e) => {
    e.preventDefault();
    onSave({
      study_type: form.study_type,
      subject: form.subject,
      topic: form.topic,
      total_questions: form.total_questions ? Number(form.total_questions) : undefined,
      correct_answers: form.correct_answers ? Number(form.correct_answers) : undefined,
      duration_minutes: form.duration_minutes ? Number(form.duration_minutes) : undefined,
      notes: form.notes || undefined,
    });
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-background/80 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Panel */}
      <div className="relative z-10 w-full sm:max-w-md bg-card border border-border rounded-t-2xl sm:rounded-2xl shadow-2xl animate-slide-up overflow-hidden">

        {/* Header */}
        <div className="flex items-center justify-between px-5 py-4 border-b border-border/60">
          <div>
            <h2 className="text-sm font-bold text-foreground">Estudo extra</h2>
            <p className="text-[10px] text-muted-foreground">Registre o que estudou fora da missão</p>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-md text-muted-foreground hover:text-foreground hover:bg-muted transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Success state */}
        {savedOk ? (
          <div className="flex flex-col items-center justify-center py-12 gap-3">
            <div className="w-12 h-12 rounded-full bg-success/10 flex items-center justify-center">
              <CheckCircle2 className="w-6 h-6 text-success" />
            </div>
            <p className="text-sm font-semibold text-foreground">Registrado com sucesso</p>
            <p className="text-xs text-muted-foreground">O sistema vai incorporar isso às próximas missões.</p>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="p-5 space-y-4 max-h-[70vh] overflow-y-auto">

            {/* Type pills */}
            <div>
              <FieldLabel>Tipo de estudo</FieldLabel>
              <div className="flex flex-wrap gap-2">
                {STUDY_TYPES.map(t => (
                  <button
                    key={t.id}
                    type="button"
                    onClick={() => set('study_type', t.id)}
                    className={cn(
                      'px-3 py-1.5 rounded-full text-xs font-medium border transition-all',
                      form.study_type === t.id
                        ? 'bg-foreground text-background border-foreground'
                        : 'bg-card text-muted-foreground border-border hover:border-foreground/40 hover:text-foreground'
                    )}
                  >
                    {t.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Subject */}
            <div>
              <FieldLabel>Matéria</FieldLabel>
              <select
                value={form.subject}
                onChange={e => set('subject', e.target.value)}
                className={cn(
                  'w-full rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground',
                  'focus:outline-none focus:ring-1 focus:ring-ring appearance-none cursor-pointer'
                )}
                required
              >
                <option value="" disabled>Selecione a matéria...</option>
                {SUBJECTS.map(s => <option key={s}>{s}</option>)}
              </select>
            </div>

            {/* Topic */}
            <div>
              <FieldLabel>Tópico</FieldLabel>
              <Input
                type="text"
                placeholder="Ex: Direitos Fundamentais"
                value={form.topic}
                onChange={e => set('topic', e.target.value)}
                required
              />
            </div>

            {/* Numbers row */}
            {['practice', 'simulado'].includes(form.study_type) && (
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <FieldLabel>Questões</FieldLabel>
                  <Input
                    type="number" min="0" placeholder="30"
                    value={form.total_questions}
                    onChange={e => set('total_questions', e.target.value)}
                  />
                </div>
                <div>
                  <FieldLabel>Acertos</FieldLabel>
                  <Input
                    type="number" min="0" placeholder="24"
                    value={form.correct_answers}
                    onChange={e => set('correct_answers', e.target.value)}
                  />
                </div>
              </div>
            )}

            {/* Duration */}
            <div>
              <FieldLabel>Tempo estudado (min)</FieldLabel>
              <Input
                type="number" min="0" placeholder="50"
                value={form.duration_minutes}
                onChange={e => set('duration_minutes', e.target.value)}
              />
            </div>

            {/* Notes */}
            <div>
              <FieldLabel>Observações <span className="normal-case font-normal text-muted-foreground/60">(opcional)</span></FieldLabel>
              <textarea
                rows={2}
                placeholder="Ex: Dificuldade em interpretação..."
                value={form.notes}
                onChange={e => set('notes', e.target.value)}
                className={cn(
                  'w-full rounded-lg border border-border bg-background px-3 py-2 text-sm text-foreground resize-none',
                  'placeholder:text-muted-foreground/50 focus:outline-none focus:ring-1 focus:ring-ring'
                )}
              />
            </div>

            {/* Submit */}
            <Button type="submit" className="w-full h-11 font-semibold" disabled={isSaving}>
              {isSaving ? (
                <><Loader2 className="w-4 h-4 mr-2 animate-spin" />Salvando...</>
              ) : (
                'Registrar estudo'
              )}
            </Button>
          </form>
        )}
      </div>
    </div>
  );
}