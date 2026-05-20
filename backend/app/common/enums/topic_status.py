from enum import Enum


class TopicStatus(str, Enum):

    NEW = "NEW"

    LEARNING = "LEARNING"

    REVIEW = "REVIEW"

    MASTERED = "MASTERED"

    OVERDUE = "OVERDUE"