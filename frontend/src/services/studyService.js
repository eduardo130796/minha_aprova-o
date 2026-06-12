import { api } from "./api";

export const studyService = {
  async createSession(payload) {
    const response = await api.post("/study/sessions", payload);
    return response.data;
  },

  async createStudySession(payload) {
    return this.createSession(payload);
  },
};