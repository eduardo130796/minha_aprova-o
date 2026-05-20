import { api } from "./api"

export async function getReviews() {

    const response = await api.get(
        "reviews/"
    )

    return response.data
}