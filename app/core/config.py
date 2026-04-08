from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Proyecto
    PROJECT_NAME: str = "Back-Fragance"
    SERVER_PORT: int = 8080

    # Seguridad
    API_KEY: str

    # CORS (Se lee como string y luego lo convertimos a lista si es necesario)
    CORS_ALLOWED_ORIGINS: str

    # IA (OpenRouter - Modelo de Texto)
    OPENAI_API_KEY: str
    OPENAI_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENAI_MODEL: str = "openrouter/free"

    # Vision (OpenRouter - Modelo de Imagen)
    VISION_API_KEY: str
    VISION_BASE_URL: str = "https://openrouter.ai/api/v1"
    VISION_MODEL: str = "openrouter/free"

    # Archivos (5MB convertidos a bytes)
    # FastAPI maneja esto diferente a Spring, guardaremos el límite aquí para usarlo luego.
    MAX_FILE_SIZE_BYTES: int = 5 * 1024 * 1024

    @property
    def cors_origins_list(self) -> List[str]:
        """Convierte el string de orígenes separados por coma en una lista de Python"""
        return [
            origin.strip()
            for origin in self.CORS_ALLOWED_ORIGINS.split(",")
            if origin.strip()
        ]

    # Configuración para que lea el archivo .env
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",  # Ignora variables de entorno del sistema que no nos interesan
    )


# Instanciamos el objeto para importarlo en toda la aplicación
settings = Settings()
