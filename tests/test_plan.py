import os

from app.main import app
from dotenv import load_dotenv
from fastapi.testclient import TestClient

# Cargamos variables de entorno
load_dotenv()

client = TestClient(app)
llave_secreta = os.getenv("API_KEY")


# --- 1. TEST DE ÉXITO (CAMINO FELIZ) ---
def test_read_plan_success():
    """Prueba que el endpoint responda 200 OK con datos correctos"""
    assert llave_secreta is not None, "Error: No se pudo cargar la API_KEY del .env"

    headers = {"X-API-Key": llave_secreta}

    response = client.get(
        "/generatePlan?descripcion=tengo una reunion de oficina", headers=headers
    )

    assert response.status_code == 200
    assert "plan" in response.json()


# --- 2. TEST DE SEGURIDAD (SIN LLAVE) ---
def test_read_plan_unauthorized():
    """Prueba que el endpoint rechace peticiones sin el header X-API-Key"""

    # Hacemos la petición SIN pasarle la variable 'headers'
    response = client.get("/generatePlan?descripcion=tengo una reunion de oficina")

    # Debe devolver 401 Unauthorized
    assert response.status_code == 401


# --- 3. TEST DE VALIDACIÓN (FALTAN DATOS) ---
def test_read_plan_missing_parameters():
    """Prueba que el backend rechace la petición si falta el parámetro 'descripcion'"""
    headers = {"X-API-Key": llave_secreta}

    # Hacemos la petición al endpoint, pero sin la parte de "?descripcion=..."
    response = client.get("/generatePlan", headers=headers)

    # Tu backend está configurado para devolver 400 Bad Request en este caso
    assert response.status_code == 400
