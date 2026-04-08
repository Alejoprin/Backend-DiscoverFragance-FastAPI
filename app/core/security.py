from app.core.config import settings
from fastapi import HTTPException, Security, status
from fastapi.security.api_key import APIKeyHeader

# Definimos que buscaremos el header "X-API-Key"
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: str = Security(api_key_header)):
    """
    Equivalente a ApiKeyInterceptor.java.
    Se inyectará en los endpoints para protegerlos.
    """
    if not api_key or api_key != settings.API_KEY:
        # En FastAPI, levantar un HTTPException interrumpe el flujo y devuelve el error,
        # exactamente igual que cuando devolvías 'false' en el preHandle de Java.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={
                "code": 401,
                "message": "API Key inválida o ausente. Incluye el header X-API-Key",
            },
        )
    return api_key
