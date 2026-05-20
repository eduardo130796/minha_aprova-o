export interface TopicOverview {
    id: number
    name: string
    mastery: number
    retention: number
    accuracy: number
    strategic_score: number
    risk_level: string
    questions_answered: number
    reviews_pending: number
    status: string
    last_studied?: string
}

export interface SubjectOverview {
    id: number
    name: string
    progress: number
    mastery_avg: number
    retention_avg: number
    total_questions: number
    critical_topics: number
    mastered_topics: number
    topics: TopicOverview[]
}

export interface EditalOverviewResponse {
    overall_progress: number
    total_xp: number
    level: number
    subjects: SubjectOverview[]
}