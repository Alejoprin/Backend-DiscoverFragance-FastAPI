from typing import List

from app.domains.catalog.api.schemas import Perfume
from app.domains.catalog.application.fragance_agent import FraganceAgent
from app.domains.catalog.infrastructure.json_repository import JsonPerfumeRepository
from app.domains.catalog.infrastructure.openai_client import OpenRouterClient
from fastapi import APIRouter, Depends, Query

router = APIRouter(tags=["Fragrance Catalog"])

# --- DEPENDENCY INJECTION ---
# Instanciamos el repo y el llm una sola vez para toda la app (Patrón Singleton)
repo_instance = JsonPerfumeRepository()
llm_instance = OpenRouterClient()


def get_fragance_agent() -> FraganceAgent:
    return FraganceAgent(repository=repo_instance, llm_client=llm_instance)


# --- ENDPOINTS ---
@router.get("/generateFraganceAdult", response_model=List[Perfume])
async def generate_fragance_adult(
    actitud: str = Query(..., min_length=2, max_length=50),
    plan: str = Query(..., min_length=2, max_length=50),
    look: str = Query(..., min_length=2, max_length=50),
    genero: str = Query(...),
    agent: FraganceAgent = Depends(get_fragance_agent),
):
    params = {"genero": genero, "actitud": actitud, "plan": plan, "look": look}
    # Como el agente ahora es async, usamos await
    perfumes = await agent.recommend_perfumes(params)
    return perfumes


@router.get("/generateFraganceKids", response_model=List[Perfume])
async def generate_fragance_kids(
    color: str = Query(..., min_length=2, max_length=50),
    superheroe: str = Query(..., min_length=2, max_length=50),
    animal: str = Query(..., min_length=2, max_length=50),
    genero: str = Query(...),
    agent: FraganceAgent = Depends(get_fragance_agent),
):
    params = {
        "color": color,
        "superheroe": superheroe,
        "animal": animal,
        "genero": genero,
    }
    perfumes = await agent.recommend_perfumes(params)
    return perfumes
