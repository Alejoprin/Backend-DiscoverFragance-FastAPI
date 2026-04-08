import logging

from app.domains.look.api.schemas import LookEnum, LookResponse
from app.domains.look.ports.interfaces import VisionClient

logger = logging.getLogger(__name__)


class LookAgent:
    def __init__(self, vision_client: VisionClient):
        self.vision_client = vision_client

    async def analyze_image(self, image_bytes: bytes, mime_type: str) -> LookResponse:
        prompt = """Analyze this image and determine the fashion style.

Return ONLY a JSON object with this exact format (no other text):
{"look": "STYLE", "description": "2-3 sentence description"}

Style must be one of: casual, elegante, deportivo, urban, hippie

Choose the most appropriate style based on the clothing and overall appearance."""

        try:
            response = await self.vision_client.analyze(image_bytes, mime_type, prompt)
            return self._parse_response(response)
        except Exception as e:
            logger.error(f"Error LLM process in LookAgent: {e}")
            return LookResponse(
                look=LookEnum.CASUAL, description=f"Valor por defecto, ERROR: {str(e)}"
            )

    def _parse_response(self, response: str) -> LookResponse:
        try:
            lower_response = response.lower()

            if "casual" in lower_response:
                look_type = LookEnum.CASUAL
            elif any(w in lower_response for w in ["elegante", "elegant", "formal"]):
                look_type = LookEnum.ELEGANTE
            elif any(w in lower_response for w in ["deportivo", "sporty", "athletic"]):
                look_type = LookEnum.DEPORTIVO
            elif any(w in lower_response for w in ["urban", "street"]):
                look_type = LookEnum.URBAN
            elif any(w in lower_response for w in ["hippie", "bohemian", "boho"]):
                look_type = LookEnum.HIPPIE
            else:
                look_type = LookEnum.CASUAL

            return LookResponse(look=look_type, description=response)
        except Exception:
            return LookResponse(look=LookEnum.CASUAL, description=response)
