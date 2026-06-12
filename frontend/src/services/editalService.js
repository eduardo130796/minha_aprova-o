import { api } from "./api";

export const editalService = {

  async getEditalOverview() {

    const response = await api.get(
      "curriculum/edital"
    );

    return response.data;
  },
};