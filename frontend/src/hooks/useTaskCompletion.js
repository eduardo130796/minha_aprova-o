import { useMutation, useQueryClient } from '@tanstack/react-query';
import { studyService } from '../services/studyService';
import { plannerService } from '../services/plannerService';

export function useTaskCompletion() {

  const queryClient = useQueryClient();

  return useMutation({

    mutationFn: async ({ taskId, sessionData }) => {

      await studyService.createSession(sessionData);

      return await plannerService.completeTask(taskId);

    },

    onSuccess: async () => {

      await queryClient.invalidateQueries({
        queryKey: ['mission-today']
      });

      await queryClient.refetchQueries({
        queryKey: ['mission-today']
      });

      queryClient.invalidateQueries({
        queryKey: ['dashboard']
      });

      queryClient.invalidateQueries({
        queryKey: ['reviews']
      });

      queryClient.invalidateQueries({
        queryKey: ['progress']
      });
    }
  });
}