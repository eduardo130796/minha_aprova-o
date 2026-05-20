import { api } from "./api"

export async function getEditalOverview() {
    const response = await api.get("/curriculum/edital")

    return response.data.data
}