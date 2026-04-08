import base64
import logging

from app.core.config import settings
from app.domains.look.ports.interfaces import VisionClient
from openai import AsyncOpenAI

logger = logging.getLogger(__name__)


class OpenRouterVisionClient(VisionClient):
    def __init__(self):
        # Usamos las credenciales exclusivas de Vision definidas en .env
        self.client = AsyncOpenAI(
            api_key=settings.VISION_API_KEY, base_url=settings.VISION_BASE_URL
        )

    async def analyze(self, image_bytes: bytes, mime_type: str, prompt: str) -> str:
        try:
            # 1. Convertir los bytes de la imagen a Base64
            base64_image = base64.b64encode(image_bytes).decode("utf-8")

            # 2. Crear el Data URI que requiere OpenRouter/OpenAI para visión
            image_data_uri = f"data:{mime_type};base64,{base64_image}"

            # 3. Enviar el prompt multimodal
            response = await self.client.chat.completions.create(
                model=settings.VISION_MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": image_data_uri}},
                        ],
                    }
                ],
                temperature=0.7,
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error calling Vision LLM: {e}")
            raise
