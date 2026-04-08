import logging

from app.domains.actitud.api.schemas import ActitudEnum, ActitudResponse
from app.domains.actitud.ports.interfaces import LlmClient

logger = logging.getLogger(__name__)


class ActitudAgent:
    def __init__(self, llm_client: LlmClient):
        self.llm_client = llm_client

    async def analyze_description(self, description: str) -> ActitudResponse:
        prompt = f"""Analyze this description and determine the person's attitude or vibe: "{description}"

Return ONLY a JSON object with this exact format (no other text):
{{"actitud": "ATTITUDE", "description": "2-3 sentence description"}}

Attitude must be one of: seguridad, relajacion, sofisticacion, atrevimiento, coqueteria, energia

Consider the person's mood, energy level, and overall feeling described."""

        try:
            response = await self.llm_client.generate(prompt)
            return self._parse_response(response)
        except Exception as e:
            logger.error(f"Error LLM process in ActitudAgent: {e}")
            return ActitudResponse(
                actitud=ActitudEnum.SEGURIDAD,
                description=f"Valor por defecto, ERROR: {str(e)}",
            )

    def _parse_response(self, response: str) -> ActitudResponse:
        try:
            lower_response = response.lower()

            # Lógica de fallback basada en palabras clave (igual que en tu Java)
            if any(
                w in lower_response
                for w in ["seguridad", "confidence", "confident", "secure"]
            ):
                actitud_type = ActitudEnum.SEGURIDAD
            elif any(
                w in lower_response
                for w in ["relajacion", "relax", "relaxed", "calm", "chill"]
            ):
                actitud_type = ActitudEnum.RELAJACION
            elif any(
                w in lower_response
                for w in ["sofisticacion", "sophisticated", "elegance", "classy"]
            ):
                actitud_type = ActitudEnum.SOFISTICACION
            elif any(
                w in lower_response
                for w in ["atrevimiento", "bold", "daring", "adventurous"]
            ):
                actitud_type = ActitudEnum.ATREVIMIENTO
            elif any(
                w in lower_response
                for w in ["coqueteria", "flirty", "charming", "seductive"]
            ):
                actitud_type = ActitudEnum.COQUETERIA
            elif any(
                w in lower_response
                for w in ["energia", "energy", "energetic", "vibrant", "dynamic"]
            ):
                actitud_type = ActitudEnum.ENERGIA
            else:
                actitud_type = ActitudEnum.SEGURIDAD

            return ActitudResponse(actitud=actitud_type, description=response)
        except Exception:
            return ActitudResponse(actitud=ActitudEnum.SEGURIDAD, description=response)
