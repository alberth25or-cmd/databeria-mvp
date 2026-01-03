"""
Endpoint para procesamiento de archivos CSV
"""
from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional
from app.models.schemas import ChartType, ChartResponse, ErrorResponse
from app.core.config import settings

router = APIRouter(prefix="/upload-csv", tags=["CSV"])


@router.post(
    "/",
    responses={
        200: {"model": ChartResponse, "description": "Gráfico generado exitosamente"},
        400: {"model": ErrorResponse, "description": "Error en la validación del archivo"},
        422: {"model": ErrorResponse, "description": "Error en el formato de datos"},
        500: {"model": ErrorResponse, "description": "Error interno del servidor"},
        501: {"model": ErrorResponse, "description": "Endpoint en desarrollo"},
    },
    summary="Subir archivo CSV y generar gráfico",
    description="""
    Endpoint para subir un archivo CSV y generar un gráfico profesional.
    
    **Características:**
    - Valida formato CSV
    - Detecta automáticamente tipos de columnas (categóricas vs numéricas)
    - Permite especificar tipo de gráfico o auto-detectar
    - Retorna gráfico con estilos Databeria aplicados
    
    **Límites:**
    - Tamaño máximo: 10MB
    - Extensiones permitidas: .csv
    """,
)
async def upload_csv(
    file: UploadFile = File(..., description="Archivo CSV a procesar"),
    chart_type: Optional[str] = Form(None, description="Tipo de gráfico deseado (opcional)"),
):
    """
    Procesa un archivo CSV y genera un gráfico
    
    **Parámetros:**
    - `file`: Archivo CSV válido
    - `chart_type`: Tipo de gráfico (bar, line, pie, etc.) - opcional
    
    **Retorna:**
    - Gráfico generado en formato HTML y JSON (Plotly)
    """
    # Validar extensión del archivo
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="El archivo debe tener un nombre válido"
        )
    
    file_extension = file.filename.split(".")[-1].lower()
    if file_extension not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Extensión no permitida. Extensiones válidas: {', '.join(settings.allowed_extensions)}"
        )
    
    # Validar tamaño del archivo
    # Nota: FastAPI maneja esto automáticamente, pero podemos agregar validación adicional
    # si es necesario
    
    # Validar chart_type si se proporciona
    if chart_type:
        try:
            ChartType(chart_type)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail=f"Tipo de gráfico inválido. Tipos válidos: {', '.join([ct.value for ct in ChartType])}"
            )
    
    # TODO: Implementar lógica de procesamiento CSV
    # 1. Leer archivo CSV
    # 2. Validar estructura
    # 3. Detectar tipos de columnas
    # 4. Convertir a DataFrame
    # 5. Generar gráfico (pendiente implementación)
    
    # Respuesta temporal (placeholder)
    return JSONResponse(
        status_code=501,
        content={
            "error": "Endpoint en desarrollo",
            "details": "La lógica de procesamiento CSV será implementada en la siguiente fase"
        }
    )

