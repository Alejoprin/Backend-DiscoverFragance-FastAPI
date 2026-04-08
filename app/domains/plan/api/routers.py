# Reutilizamos el cliente de infraestructura que ya creamos en catalog
from app.domains.catalog.infrastructure.openai_client import OpenRouterClient
from app.domains.plan.api.schemas import PlanResponse
from app.domains.plan.application.plan_agent import PlanAgent
from fastapi import APIRouter, Depends, Query

router = APIRouter(tags=["Plan Classification"])

llm_instance = OpenRouterClient()


def get_plan_agent() -> PlanAgent:
    return PlanAgent(llm_client=llm_instance)


@router.get("/generatePlan", response_model=PlanResponse)
async def generate_plan(
    descripcion: str = Query(..., min_length=5, max_length=300),
    agent: PlanAgent = Depends(get_plan_agent),
):
    return await agent.analyze_plan(descripcion)
