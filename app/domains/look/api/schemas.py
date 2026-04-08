from enum import Enum

from pydantic import BaseModel, Field


class LookEnum(str, Enum):
    CASUAL = "casual"
    ELEGANTE = "elegante"
    DEPORTIVO = "deportivo"
    URBAN = "urban"
    HIPPIE = "hippie"


class LookResponse(BaseModel):
    look: LookEnum = Field(..., example="casual")
    description: str = Field(..., example="Look relajado y cotidiano con ropa cómoda")
