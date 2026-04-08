from app.domains.actitud.api.schemas import ActitudResponse
from app.domains.actitud.application.actitud_agent import ActitudAgent
from app.domains.catalog.infrastructure.openai_client import OpenRouterClient
from fastapi import APIRouter, Depends, Query

router = APIRouter(tags=["Actitud Classification"])

llm_instance = OpenRouterClient()


def get_actitud_agent() -> ActitudAgent:
    return ActitudAgent(llm_client=llm_instance)


@router.get("/generateActitud", response_model=ActitudResponse)
async def generate_actitud(
    descripcion: str = Query(..., min_length=5, max_length=300),
    agent: ActitudAgent = Depends(get_actitud_agent),
):
    return await agent.analyze_description(descripcion)
