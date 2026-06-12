import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMission } from '../hooks/useMission';
import { useExtraStudy } from '../hooks/useExtraStudy';
import { studyService } from '../services/studyService';
import {
  ArrowLeft, Clock, Hash, SkipForward, Flag, Plus
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';
import LoadingState from '../components/shared/LoadingState';
import FocusTimer from '../components/focus/FocusTimer';
import MissionProgressBar from '../components/focus/MissionProgressBar';
import StrategicContext from '../components/focus/StrategicContext';
import CompletionScreen from '../components/focus/CompletionScreen';
import ExtraStudyModal from '../components/shared/ExtraStudyModal';
import TaskCompletionModal from '../components/focus/TaskCompletionModal';

const MODE_MAP = {
  study:    'Leitura e anotação',
  practice: 'Resolução de questões',
};

export default function Focus() {
  const navigate = useNavigate();
  const { tasks, isCompleting, completedCount, totalCount } = useMission();
  const extraStudy = useExtraStudy();

  const [justCompleted, setJustCompleted] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);
  


  const urlParams = new URLSearchParams(window.location.search);
  const taskId = Number(urlParams.get('taskId'));
  const task = tasks.find(t => t.id === taskId);

  // Loading
  if (!task && tasks.length === 0) return <LoadingState message="Entrando em modo foco..." />;

  // Not found
  if (!task) {
    return (
      <div className="flex flex-col items-center justify-center py-24 gap-4 animate-fade-in">
        <p className="text-sm text-muted-foreground">Tarefa não encontrada.</p>
        <Button variant="outline" size="sm" onClick={() => navigate('/')}>
          <ArrowLeft className="w-3.5 h-3.5 mr-1.5" /> Voltar
        </Button>
      </div>
    );
  }

  const currentIndex = tasks.findIndex(t => t.id === taskId);
  const missionComplete =
    tasks.length > 0 &&
    tasks.every(
      t => t.completed
    );

  const handleComplete = () => {
    setIsModalOpen(true);
  };

  const handleSkip = async () => {
    await studyService.skipTask(task.id);
    const remaining = tasks.filter(
      t => !t.completed
    );
    if (remaining.length > 0) {
      navigate(`/focus?taskId=${remaining[0].id}`, { replace: true });
    } else {
      navigate('/');
    }
  };

  const handleNext = () => {

    setIsModalOpen(false);

    setJustCompleted(false);

    const remaining = tasks.filter(
      t => !t.completed
    );

    if (remaining.length > 0) {

      navigate(
        `/focus?taskId=${remaining[0].id}`,
        { replace: true }
      );

      return;
    }

    navigate('/');

  };

  // Completion screen
  if (justCompleted) {
    return (
      <>
        <CompletionScreen
          task={task}
          tasks={tasks}
          completedCount={completedCount}
          totalCount={totalCount}
          missionComplete={missionComplete}
          onNext={handleNext}
          onOpenExtraStudy={extraStudy.open}
        />
        <ExtraStudyModal
          isOpen={extraStudy.isOpen}
          onClose={extraStudy.close}
          onSave={extraStudy.save}
          isSaving={extraStudy.isSaving}
          savedOk={extraStudy.savedOk}
        />
      </>
    );
  }

  return (
    <>
      <div className="max-w-lg mx-auto pb-24 sm:pb-10">

        {/* Top nav */}
        <div className="flex items-center justify-between mb-10">
          <button
            onClick={() => navigate('/')}
            className="flex items-center gap-1.5 text-xs text-muted-foreground hover:text-foreground transition-colors"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Missão
          </button>
          <button
            onClick={extraStudy.open}
            className="flex items-center gap-1.5 text-xs text-muted-foreground hover:text-foreground transition-colors"
          >
            <Plus className="w-3.5 h-3.5" />
            Estudo extra
          </button>
        </div>

        {/* Mission progress bar */}
        <div className="mb-10 animate-fade-in">
          <MissionProgressBar
            completedCount={completedCount}
            totalCount={totalCount}
            currentIndex={currentIndex}
          />
        </div>

        {/* Main task block */}
        <div className="mb-8 animate-fade-in">
          {/* Eyebrow */}
          <p className="text-[10px] font-semibold uppercase tracking-widest text-muted-foreground/60 mb-3">
            Tarefa {currentIndex + 1} de {totalCount}
          </p>

          {/* Subject */}
          <h1 className="text-2xl sm:text-3xl font-bold text-foreground tracking-tight leading-tight mb-1">
            {task.subject_name}
          </h1>
          <p className="text-sm text-muted-foreground mb-6">
            {task.topic_name}
          </p>

          {/* Stats row */}
          <div className="flex items-center gap-4 flex-wrap mb-6">
            <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <Hash className="w-3.5 h-3.5" />
              <span className="font-semibold text-foreground tabular-nums">{task.questions}</span>
              <span>questões</span>
            </div>
            <div className="w-px h-3 bg-border/60" />
            <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <Clock className="w-3.5 h-3.5" />
              <span className="font-semibold text-foreground tabular-nums">{task.estimated_effort}</span>
              <span>min</span>
            </div>
            {task.recommended_mode && (
              <>
                <div className="w-px h-3 bg-border/60" />
                <span className="text-xs text-muted-foreground">
                  {MODE_MAP[task.recommended_mode] || task.recommended_mode}
                </span>
              </>
            )}
          </div>

          {/* Divider */}
          <div className="h-px bg-border/40 mb-6" />

          {/* Strategic context */}
          <StrategicContext task={task} />
        </div>

        {/* Timer */}
        <div className="flex justify-center mb-10 animate-fade-in" style={{ animationDelay: '200ms' }}>
          <FocusTimer estimatedMinutes={task.estimated_effort} />
        </div>

        {/* Primary action */}
        <div className="space-y-2 animate-slide-up" style={{ animationDelay: '300ms' }}>
          <Button
            className="w-full h-12 text-sm font-semibold"
            onClick={handleComplete}
            disabled={isCompleting}
          >
            {isCompleting ? 'Concluindo...' : 'Concluir tarefa'}
          </Button>

            <button
              onClick={handleSkip}
              className="w-full flex items-center justify-center gap-1.5 h-9 rounded-lg border border-border text-xs font-medium text-muted-foreground hover:text-foreground hover:border-foreground/30 transition-colors"
            >
              <SkipForward className="w-3 h-3" /> Pular tarefa
            </button>
          </div>
        </div>

      <TaskCompletionModal
        isOpen={isModalOpen}
        onClose={() => setIsModalOpen(false)}
        task={task}
        onSuccess={() => {

          setIsModalOpen(false);

          setJustCompleted(true);

        }}
      />

      <ExtraStudyModal
        isOpen={extraStudy.isOpen}
        onClose={extraStudy.close}
        onSave={extraStudy.save}
        isSaving={extraStudy.isSaving}
        savedOk={extraStudy.savedOk}
      />
    </>
  );
}