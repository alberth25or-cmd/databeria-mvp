"""
FastAPI application principal - Databeria

Aplicación backend para generación automática de gráficos profesionales
a partir de CSV o texto en lenguaje natural.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.routes import csv, text, charts

# Crear aplicación FastAPI
app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=settings.api_description,
    debug=settings.debug,
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc",  # ReDoc
    openapi_url="/openapi.json",  # OpenAPI schema
)

# CORS - Configuración para permitir requests desde frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar orígenes permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(csv.router)  # /upload-csv (legacy, pendiente migración)
app.include_router(text.router)  # /text-to-chart
app.include_router(charts.router)  # /charts/* (nuevos endpoints)


@app.get(
    "/",
    tags=["General"],
    summary="Endpoint raíz",
    description="Retorna información básica de la API"
)
async def root():
    """
    Endpoint raíz de la API
    
    Retorna información básica sobre la versión y estado de la API.
    """
    return {
        "message": "Databeria API",
        "version": settings.api_version,
        "status": "ok",
        "docs": "/docs",
        "health": "/health"
    }


@app.get(
    "/health",
    tags=["General"],
    summary="Health check",
    description="Verifica el estado de salud de la API"
)
async def health():
    """
    Health check endpoint
    
    Útil para monitoreo y verificación de que el servicio está activo.
    """
    return {
        "status": "healthy",
        "version": settings.api_version
    }

