import { api } from "./api"

export async function getTodayRecommendations() {

    const response = await api.get(
        "/recommendations/today"
    )

    return response.data
}