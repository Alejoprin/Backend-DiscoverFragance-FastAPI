import logging

from app.core.config import settings
from app.core.exceptions import (
    global_exception_handler,
    http_exception_handler,
    validation_exception_handler,
)
from app.core.rate_limit import RateLimitMiddleware
from app.core.security import verify_api_key
from app.domains.actitud.api.routers import router as actitud_router
from app.domains.catalog.api.routers import router as catalog_router
from app.domains.look.api.routers import router as look_router
from app.domains.plan.api.routers import router as plan_router
from fastapi import Depends, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

# Configuramos Python para que muestre los logs de nivel INFO en la consola
logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")

# Creamos la aplicación. Note que inyectamos 'verify_api_key' globalmente.
# Esto reemplaza el registry.addPathPatterns("/**") de Java.
app = FastAPI(title=settings.PROJECT_NAME, dependencies=[Depends(verify_api_key)])

# 1. Configuración de CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Configuración de Rate Limit
app.add_middleware(RateLimitMiddleware)

# 3. Registro de Excepciones
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)


@app.get("/")
async def root():
    return {
        "message": "Si ves esto, es porque mandaste el X-API-Key correcto y no te has pasado de las 20 peticiones."
    }


# Registro de rutas de los dominios
app.include_router(catalog_router)
app.include_router(plan_router)
app.include_router(actitud_router)
app.include_router(look_router)
