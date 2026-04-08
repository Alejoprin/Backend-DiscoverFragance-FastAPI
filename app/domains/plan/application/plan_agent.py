import json
import logging

from app.domains.plan.api.schemas import PlanEnum, PlanResponse
from app.domains.plan.ports.interfaces import LlmClient

logger = logging.getLogger(__name__)


class PlanAgent:
    def __init__(self, llm_client: LlmClient):
        self.llm_client = llm_client

    async def analyze_plan(self, description: str) -> PlanResponse:
        prompt = f"""The user describes their plan as: "{description}"

Classify it into exactly ONE of these categories:
- trabajo
- cita romantica
- en casita
- gym
- fiesta

Respond ONLY with a JSON object, no explanation, no markdown:
{{"plan": "trabajo", "description": "brief reason"}}"""

        try:
            response = await self.llm_client.generate(prompt)
            return self._parse_response(response)
        except Exception as e:
            logger.error(f"Error LLM process in PlanAgent: {e}")
            return PlanResponse(
                plan=PlanEnum.TRABAJO, description=f"Valor por defecto, ERROR: {str(e)}"
            )

    def _parse_response(self, response: str) -> PlanResponse:
        try:
            clean = response.replace("```json", "").replace("```", "").strip()
            node = json.loads(clean)

            plan_str = str(node.get("plan", "trabajo")).lower().strip()

            # Mapeo manual por si la IA devuelve algo ligeramente distinto
            plan_map = {
                "cita romantica": PlanEnum.CITA_ROMANTICA,
                "en casita": PlanEnum.EN_CASITA,
                "gym": PlanEnum.GYM,
                "fiesta": PlanEnum.FIESTA,
            }
            plan_type = plan_map.get(plan_str, PlanEnum.TRABAJO)

            desc = node.get("description", response)
            return PlanResponse(plan=plan_type, description=desc)
        except Exception:
            return PlanResponse(plan=PlanEnum.TRABAJO, description=response)
