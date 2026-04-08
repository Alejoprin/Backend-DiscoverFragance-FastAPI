from enum import Enum

from pydantic import BaseModel, Field


class PlanEnum(str, Enum):
    TRABAJO = "trabajo"
    CITA_ROMANTICA = "cita romantica"
    EN_CASITA = "en casita"
    GYM = "gym"
    FIESTA = "fiesta"


class PlanResponse(BaseModel):
    plan: PlanEnum = Field(..., example="trabajo")
    description: str = Field(..., example="Ambiente profesional y formal de oficina")
