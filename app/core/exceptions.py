from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException


# 1. Manejador para errores de Validación y Parámetros faltantes (Equivalente a ConstraintViolation y MissingServletRequestParameter)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    # Toma el primer error de la lista
    error = exc.errors()[0]

    # Extrae el nombre del campo que falló
    field = error["loc"][-1] if error["loc"] else "unknown"

    # FastAPI cataloga como "missing" cuando falta un campo requerido
    if error["type"] == "missing":
        return JSONResponse(
            status_code=400,
            content={"code": 400, "message": f"El parámetro '{field}' es requerido"},
        )

    # Cualquier otra validación (tamaño, tipo, etc.)
    return JSONResponse(
        status_code=422,
        content={
            "code": 422,
            "message": "El valor del campo no cumple con las validaciones requeridas",
            "field": str(field),
            "detail": error["msg"],
        },
    )


# 2. Manejador para la API Key u otras excepciones controladas
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    # Si lanzamos un dict (como hicimos en security.py), lo devolvemos tal cual
    if isinstance(exc.detail, dict):
        return JSONResponse(status_code=exc.status_code, content=exc.detail)

    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": str(exc.detail)},
    )


# 3. Manejador para errores 500 (Equivalente a handleGenericError)
async def global_exception_handler(request: Request, exc: Exception):
    # Opcional: print(exc) para ver el error real en tu consola
    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "message": "Error interno del servidor. Intente más tarde",
        },
    )
