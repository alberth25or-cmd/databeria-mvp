"""
Script para ejecutar el servidor FastAPI

Uso:
    python run.py

O con uvicorn directamente:
    uvicorn app.main:app --reload
"""
import uvicorn
from app.core.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info" if not settings.debug else "debug",
    )


