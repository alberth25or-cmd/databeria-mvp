"""
Configuración centralizada de la aplicación

Carga variables de entorno desde archivo .env en la raíz del proyecto.
Si el archivo .env no existe, usa valores por defecto.
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Literal


# Obtener ruta del directorio raíz del proyecto (donde está .env)
BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
ENV_FILE = BASE_DIR / ".env"


class Settings(BaseSettings):
    """
    Configuración de la aplicación desde variables de entorno
    
    Las variables se cargan desde:
    1. Archivo .env en la raíz del proyecto
    2. Variables de entorno del sistema
    3. Valores por defecto (si no se encuentran)
    """
    
    # API Configuration
    api_title: str = "Databeria API"
    api_version: str = "1.0.0"
    api_description: str = "Plataforma de generación automática de gráficos profesionales"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    
    # AI Engine
    ai_engine: Literal["openai", "anthropic", "mock"] = "mock"
    ai_api_key: str = ""
    ai_model: str = "gpt-4o-mini"
    
    # File Upload
    max_upload_size: int = 10485760  # 10MB
    allowed_extensions: list[str] = ["csv"]
    
    # Chart Export
    export_formats: list[str] = ["web", "instagram", "report"]
    export_quality: str = "high"
    
    class Config:
        env_file = str(ENV_FILE) if ENV_FILE.exists() else None
        env_file_encoding = "utf-8"
        case_sensitive = False
        # Permite leer variables de entorno del sistema también
        env_prefix = ""


# Instancia global de configuración
settings = Settings()

