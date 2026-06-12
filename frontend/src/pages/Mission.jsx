import { useMission } from '../hooks/useMission';
import { useExtraStudy } from '../hooks/useExtraStudy';
import MissionHeader from '../components/mission/MissionHeader';
import MetricsGrid from '../components/mission/MetricsGrid';
import TaskCard from '../components/mission/TaskCard';
import InsightsPanel from '../components/mission/InsightsPanel';
import NextTaskBanner from '../components/mission/NextTaskBanner';
import BonusMissionCard from '../components/mission/BonusMissionCard';
import LoadingState from '../components/shared/LoadingState';
import ExtraStudyModal from '../components/shared/ExtraStudyModal';
import { Plus } from 'lucide-react';

export default function Mission() {
  const {
    mission,
    metrics,
    tasks,
    insights,
    isLoading,
    progress,
    completedCount,
    totalCount,
    nextTask,
    bonusUnlocked,
    bonusTasks,
  } = useMission();
  const extraStudy = useExtraStudy();

  if (isLoading) return <LoadingState message="Preparando sua missão..." />;

  const pendingTasks = tasks.filter(t => !t.completed);
  const doneTasks = tasks.filter(t => t.completed);

  return (
    <>
    <div className="space-y-6 pb-20 sm:pb-8">
      <MissionHeader
        mission={mission}
        progress={progress}
        completedCount={completedCount}
        totalCount={totalCount}
      />

      <NextTaskBanner nextTask={nextTask} />

      <MetricsGrid metrics={metrics} />

      {/* Main task list */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            Tarefas do dia
          </h2>
          <span className="text-[10px] text-muted-foreground">
            {pendingTasks.length} pendente{pendingTasks.length !== 1 ? 's' : ''}
          </span>
        </div>
        <div className="space-y-2">
          {pendingTasks.map((task, i) => (
            <TaskCard key={task.id} task={task} index={i} />
          ))}
          {doneTasks.map((task, i) => (
            <TaskCard key={task.id} task={task} index={pendingTasks.length + i} />
          ))}
        </div>
      </div>

      {/* Bonus Mission Section */}
      <BonusMissionCard
        bonusUnlocked={bonusUnlocked}
        bonusTasks={bonusTasks}
        completedCount={completedCount}
        totalCount={totalCount}
      />

      <InsightsPanel insights={insights} />

      {mission?.motivation && (
        <p className="text-center text-xs text-muted-foreground/60 italic py-4 animate-fade-in">
          "{mission.motivation}"
        </p>
      )}

      {/* Extra study trigger */}
      <button
        onClick={extraStudy.open}
        className="w-full flex items-center justify-center gap-2 py-3 rounded-lg border border-dashed border-border/60 text-xs text-muted-foreground hover:text-foreground hover:border-border transition-colors"
      >
        <Plus className="w-3.5 h-3.5" />
        Registrar estudo extra
      </button>
    </div>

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