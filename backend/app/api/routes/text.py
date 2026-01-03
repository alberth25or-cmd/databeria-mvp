"""
Endpoint para conversión de texto en lenguaje natural a gráfico
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from app.models.schemas import TextToChartRequest, ChartResponse, ErrorResponse

router = APIRouter(prefix="/text-to-chart", tags=["Text"])


@router.post(
    "/",
    responses={
        200: {"model": ChartResponse, "description": "Gráfico generado exitosamente"},
        400: {"model": ErrorResponse, "description": "Error en la validación del texto"},
        422: {"model": ErrorResponse, "description": "Error en el formato de datos"},
        500: {"model": ErrorResponse, "description": "Error interno del servidor"},
        501: {"model": ErrorResponse, "description": "Endpoint en desarrollo"},
    },
    summary="Convertir texto en lenguaje natural a gráfico",
    description="""
    Endpoint para convertir texto en lenguaje natural a un gráfico profesional.
    
    **Características:**
    - Extrae datos estructurados del texto usando IA
    - Valida que solo se extraigan datos explícitos (no inventa valores)
    - Maneja ambigüedades con errores controlados
    - Retorna gráfico con estilos Databeria aplicados
    
    **Ejemplo de entrada válida:**
    ```
    "Según INEI 2024, la informalidad laboral es: Lima 63%, Arequipa 54%, Cusco 71%."
    ```
    
    **Reglas estrictas:**
    - No inventa datos
    - No infiere valores no explícitos
    - Si hay ambigüedad → error controlado
    """,
)
async def text_to_chart(request: TextToChartRequest) -> ChartResponse:
    """
    Convierte texto en lenguaje natural a gráfico
    
    **Parámetros:**
    - `text`: Texto en lenguaje natural con datos estructurados
    - `chart_type`: Tipo de gráfico deseado (opcional, se infiere si no se especifica)
    
    **Retorna:**
    - Gráfico generado en formato HTML y JSON (Plotly)
    
    **Ejemplo de request:**
    ```json
    {
        "text": "Según INEI 2024, la informalidad laboral es: Lima 63%, Arequipa 54%, Cusco 71%.",
        "chart_type": "bar"
    }
    ```
    """
    # Validar que el texto no esté vacío (ya validado por Pydantic, pero por seguridad)
    if not request.text or not request.text.strip():
        raise HTTPException(
            status_code=400,
            detail="El texto no puede estar vacío"
        )
    
    # TODO: Implementar lógica de procesamiento de texto
    # 1. Enviar texto a motor de IA
    # 2. Extraer datos estructurados (JSON válido)
    # 3. Validar que no se inventaron datos
    # 4. Convertir a DataFrame
    # 5. Generar gráfico (pendiente implementación)
    
    # Respuesta temporal (placeholder)
    return JSONResponse(
        status_code=501,
        content={
            "error": "Endpoint en desarrollo",
            "details": "La lógica de procesamiento de texto con IA será implementada en la siguiente fase"
        }
    )

