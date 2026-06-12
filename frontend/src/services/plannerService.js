import { api } from "./api";

export const plannerService = {

  async getTodayMission() {

    const response = await api.get(
      "/planner/today"
    );

    return response.data;
  },

  async generateMission() {

    const response = await api.post(
      "/planner/generate"
    );

    return response.data;
  },

  async completeTask(taskId) {

    const response = await api.post(
      `/planner/tasks/${taskId}/complete`
    );

    return response.data;
  },
};