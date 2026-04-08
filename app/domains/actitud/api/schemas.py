from enum import Enum

from pydantic import BaseModel, Field


class ActitudEnum(str, Enum):
    SEGURIDAD = "seguridad"
    RELAJACION = "relajacion"
    SOFISTICACION = "sofisticacion"
    ATREVIMIENTO = "atrevimiento"
    COQUETERIA = "coqueteria"
    ENERGIA = "energia"


class ActitudResponse(BaseModel):
    actitud: ActitudEnum = Field(..., example="seguridad")
    description: str = Field(..., example="Actitud firme y confiada")
