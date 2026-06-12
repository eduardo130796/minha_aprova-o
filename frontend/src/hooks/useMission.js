import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { plannerService } from '../services/plannerService';

export function useMission() {
  const queryClient = useQueryClient();

  const { data, isLoading, error } = useQuery({
    queryKey: ['mission-today'],
    queryFn: () => plannerService.getTodayMission(),
    staleTime: 1000 * 60 * 5,
    refetchOnWindowFocus: false,
  });

  const completeMutation = useMutation({
    mutationFn: (taskId) => plannerService.completeTask(taskId),
    onMutate: async (taskId) => {
      await queryClient.cancelQueries({ queryKey: ['mission-today'] });
      const previous = queryClient.getQueryData(['mission-today']);
      queryClient.setQueryData(['mission-today'], (old) => {
        if (!old) return old;
        return {
          ...old,
          tasks: old.tasks.map(t =>
            t.id === taskId ? { ...t, completed: true } : t
          ),
        };
      });
      return { previous };
    },
    onError: (_err, _taskId, context) => {
      queryClient.setQueryData(['mission-today'], context.previous);
    },
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ['mission-today'] });
    },
  });

  const mission = data?.mission || null;
  const metrics = data?.metrics || null;
  const tasks = data?.tasks || [];
  const insights = data?.insights || [];
  const warnings = data?.warnings || [];
  const bonusUnlocked = data?.bonus_unlocked || false;
  const bonusTasks = data?.bonus_tasks || [];


  const completedCount = tasks.filter(t => t.completed).length;
  const totalCount = tasks.length;
  const progress = totalCount > 0 ? Math.round((completedCount / totalCount) * 100) : 0;
  const nextTask = tasks.find(t => !t.completed);

  return {
    mission,
    metrics,
    tasks,
    insights,
    warnings,
    isLoading,
    error,
    completedCount,
    totalCount,
    progress,
    nextTask,
    bonusUnlocked,
    bonusTasks,
    completeTask: completeMutation.mutate,
    isCompleting: completeMutation.isPending,
  };
}