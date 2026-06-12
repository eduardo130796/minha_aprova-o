from enum import Enum


class PlanningMode(str, Enum):

    BOOTSTRAP = "BOOTSTRAP"

    CALIBRATION = "CALIBRATION"

    ADAPTIVE = "ADAPTIVE"

    RECOVERY = "RECOVERY"

    SURVIVAL = "SURVIVAL"