from app.core.config import settings
from app.domains.look.api.schemas import LookResponse
from app.domains.look.application.look_agent import LookAgent
from app.domains.look.infrastructure.vision_client import OpenRouterVisionClient
from fastapi import APIRouter, Depends, File, UploadFile
from fastapi.responses import JSONResponse

router = APIRouter(tags=["Look Detection"])

# Singleton de infraestructura
vision_client_instance = OpenRouterVisionClient()


def get_look_agent() -> LookAgent:
    return LookAgent(vision_client=vision_client_instance)


@router.post("/generateLook", response_model=LookResponse)
async def generate_look(
    foto: UploadFile = File(...), agent: LookAgent = Depends(get_look_agent)
):
    # 1. Validar formato MIME
    allowed_types = ["image/jpeg", "image/jpg", "image/png"]
    if foto.content_type not in allowed_types:
        return JSONResponse(
            status_code=422,
            content={
                "code": 422,
                "message": "Formato de imagen no válido",
                "field": "foto",
                "detail": "Solo se aceptan imágenes en formato jpg, jpeg o png",
            },
        )

    # 2. Leer archivo a memoria para validaciones y procesamiento
    foto_bytes = await foto.read()

    # 3. Validar peso (5MB)
    if len(foto_bytes) > settings.MAX_FILE_SIZE_BYTES:
        return JSONResponse(
            status_code=422,
            content={
                "code": 422,
                "message": "La imagen supera el tamaño máximo permitido",
                "field": "foto",
                "detail": "El tamaño máximo permitido es 5MB",
            },
        )

    # 4. Enviar a la IA
    return await agent.analyze_image(foto_bytes, foto.content_type)
