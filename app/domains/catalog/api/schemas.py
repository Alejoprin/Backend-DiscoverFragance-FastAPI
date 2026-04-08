from typing import List, Optional

from pydantic import BaseModel, Field, HttpUrl


class Perfume(BaseModel):
    NameProduct: str = Field(..., example="Acqua di Gio")
    Price: float = Field(..., example=89.99)
    Description: str = Field(..., example="Fragancia fresca y acuática...")
    Image: Optional[str] = Field(
        None, example="https://cdn.ejemplo.com/perfumes/acqua-di-gio.jpg"
    )
    Capacity: List[str] = Field(..., example=["50ml", "100ml", "150ml"])
    Mood: str = Field(..., example="Fresco y relajante")
    ProductLink: HttpUrl = Field(..., example="https://tienda.ejemplo.com/acqua-di-gio")
    Category: str = Field(..., example="Acuático")
    MainChords: Optional[str] = Field(None, example="Amaderado: 40% | Cítrico: 15%")
    DayTime: Optional[str] = Field(None, example="Día: 80% | Noche: 20%")
    Season: Optional[str] = Field(None, example="Invierno: 5% | Primavera: 30%")
    Projection: Optional[str] = Field(None, example="Moderada: 55%")
    Longevity: Optional[str] = Field(None, example="Duradera: 15%")
