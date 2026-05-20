import { useQuery } from "@tanstack/react-query"

import { getEditalOverview } from "../services/editalService"
import { getReviews } from "../services/reviewService"

import { EditalHero } from "../components/edital/EditalHero"
import { EditalMap } from "../components/edital/EditalMap"
import { PriorityQueue } from "../components/edital/PriorityQueue"
import { getTodayRecommendations }
    from "../services/recommendationService"

import { AIRecommendationCard }
    from "../components/edital/AIRecommendationCard"
import { StudySessionPanel } from "../components/study/StudySessionPanel"
import TodayMissionSection from "../components/edital/TodayMissionSection";

export default function EditalPage() {

    const {
        data,
        isLoading
    } = useQuery({
        queryKey: ["edital-overview"],
        queryFn: getEditalOverview,
    })
    const {
        data: recommendations
    } = useQuery({

        queryKey: ["recommendations"],

        queryFn: getTodayRecommendations,

        staleTime: 0,

        refetchOnWindowFocus: true,

        refetchOnMount: true,

        retry: false
    })

    const tasks =
    recommendations?.daily_workload?.tasks || [];

    const {
        data: reviewsData,
        isLoading: reviewsLoading
    } = useQuery({
        queryKey: ["reviews-dashboard"],
        queryFn: getReviews,
    })


    if (isLoading || reviewsLoading) {

        return (
            <div
                className="
                    flex h-[60vh]
                    items-center justify-center
                    text-white
                "
            >
                Carregando edital...
            </div>
        )

    }

    const subjects = data ?? []

    const reviews = reviewsData ?? {
        overdue: [],
        today: [],
        upcoming: []
    }

    const allTopics = subjects.flatMap(
        (subject: any) =>
            subject.topics ?? []
    )

    const overallProgress =
        subjects.length > 0
            ? subjects.reduce(
                (
                    acc: number,
                    subject: any
                ) =>
                    acc + (
                        subject.progress ?? 0
                    ),
                0
            ) / subjects.length
            : 0

    const priorityTopics = allTopics
        .sort(
            (a: any, b: any) =>
                (
                    b.strategic_priority ?? 0
                ) -
                (
                    a.strategic_priority ?? 0
                )
        )
        .slice(0, 5)

    const masteredTopics =
        allTopics.filter(
            (topic: any) =>
                topic.status === "dominado"
        ).length

    return (

        <div className="space-y-4">

            <TodayMissionSection tasks={tasks} />

            <EditalHero
                progress={overallProgress}
                subjects={subjects.length}
                criticalTopics={
                    priorityTopics.filter(
                        (t: any) =>
                            t.status === "crítico"
                    ).length
                }
                masteredTopics={
                    masteredTopics
                }
                totalTopics={
                    allTopics.length
                }
                reviews={reviews}
            />

            <StudySessionPanel
                subjects={subjects}
            />

            <div
                className="
                    grid grid-cols-12
                    gap-4
                    items-start
                "
            >

                <div
                    className="
                        col-span-12
                        xl:col-span-8
                    "
                >

                    <EditalMap
                        subjects={subjects}
                    />

                </div>
                <div
                    className="
                        col-span-12
                        xl:col-span-4
                        space-y-4
                        xl:sticky xl:top-4
                        self-start
                    "
                >

                    <AIRecommendationCard

                        insight={
                            recommendations?.ai_insight
                        }

                        generatedAt={
                            recommendations?.generated_at
                        }

                    />

                    <PriorityQueue
                        reviews={[
                            ...(reviews.overdue || []),
                            ...(reviews.today || [])
                        ]}
                    />

                </div>

            </div>

        </div>

    )
}