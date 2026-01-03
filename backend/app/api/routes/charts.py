"""
Endpoint para procesamiento de archivos CSV y generación de gráficos
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Query
from fastapi.responses import JSONResponse
from typing import Optional
from app.models.schemas import CSVInfoResponse, ChartResponse, ErrorResponse, ChartType, TextToChartRequest
from app.services.csv_parser import CSVParser
from app.services.chart_generator import ChartGenerator
from app.services.text_parser import TextParser
from app.core.config import settings
from app.utils.serialization import sanitize_plotly_dict
import pandas as pd
from io import BytesIO

router = APIRouter(prefix="/charts", tags=["Charts"])


@router.post(
    "/from-csv",
    response_model=CSVInfoResponse,
    responses={
        200: {
            "model": CSVInfoResponse,
            "description": "CSV procesado exitosamente. Retorna información sobre columnas, tipos y preview."
        },
        400: {
            "model": ErrorResponse,
            "description": "Error en la validación del archivo o estructura del CSV"
        },
        422: {
            "model": ErrorResponse,
            "description": "Error en el formato de datos"
        },
        500: {
            "model": ErrorResponse,
            "description": "Error interno del servidor"
        },
    },
    summary="Procesar archivo CSV",
    description="""
    Endpoint para procesar un archivo CSV y obtener información estructurada.
    
    **Funcionalidades:**
    - Lee y valida el archivo CSV
    - Detecta automáticamente tipos de columnas (numéricas, categóricas, fechas)
    - Valida estructura mínima (al menos 2 columnas y 1 fila)
    - Retorna preview de las primeras 5 filas
    
    **Validaciones:**
    - Extensión del archivo debe ser .csv
    - Mínimo 2 columnas
    - Mínimo 1 fila de datos (sin contar encabezado)
    
    **Límites:**
    - Tamaño máximo: 10MB (configurable)
    - Extensiones permitidas: .csv
    """,
)
async def process_csv(file: UploadFile = File(..., description="Archivo CSV a procesar")):
    """
    Procesa un archivo CSV y retorna información estructurada
    """
    # Validar que se haya proporcionado un archivo
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="El archivo debe tener un nombre válido"
        )
    
    # Validar extensión del archivo
    file_extension = file.filename.split(".")[-1].lower() if "." in file.filename else ""
    if file_extension not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Extensión no permitida. Extensiones válidas: {', '.join(settings.allowed_extensions)}"
        )
    
    try:
        # Leer contenido del archivo
        file_content = await file.read()
        
        # Validar tamaño del archivo
        if len(file_content) > settings.max_upload_size:
            raise HTTPException(
                status_code=400,
                detail=f"El archivo excede el tamaño máximo permitido de {settings.max_upload_size / 1024 / 1024:.1f}MB"
            )
        
        # Procesar CSV usando el servicio
        csv_info = await CSVParser.process_csv(file_content, file.filename)
        
        # Retornar información estructurada
        return CSVInfoResponse(**csv_info)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado al procesar el archivo: {str(e)}"
        )


@router.post(
    "/generate",
    response_model=ChartResponse,
    responses={
        200: {
            "model": ChartResponse,
            "description": "Gráfico generado exitosamente con identidad visual Databeria"
        },
        400: {
            "model": ErrorResponse,
            "description": "Error en la validación del archivo, tipo de gráfico o datos"
        },
        422: {
            "model": ErrorResponse,
            "description": "Error en el formato de datos"
        },
        500: {
            "model": ErrorResponse,
            "description": "Error interno del servidor"
        },
    },
    summary="Generar gráfico desde CSV",
    description="""
    Endpoint para generar un gráfico profesional desde un archivo CSV.
    
    **Funcionalidades:**
    - Procesa archivo CSV
    - Genera gráfico con identidad visual Databeria
    - Retorna gráfico en formato JSON (Plotly)
    - Opcionalmente exporta a imagen (PNG base64)
    
    **Tipos de gráficos soportados:**
    - `bar`: Gráfico de barras vertical
    - `bar_horizontal`: Gráfico de barras horizontal
    - `line`: Gráfico de líneas
    - `pie`: Gráfico circular
    
    **Parámetros opcionales:**
    - `title`: Título del gráfico
    - `subtitle`: Subtítulo del gráfico
    - `source`: Fuente de los datos
    - `include_image`: Si es True, incluye imagen en base64 (PNG)
    
    **Características del diseño:**
    - Paleta de colores Databeria consistente
    - Tipografía moderna (Inter)
    - Estilo minimalista y profesional
    - Preparado para web e Instagram
    """,
)
async def generate_chart(
    file: UploadFile = File(..., description="Archivo CSV a procesar"),
    chart_type: str = Form(..., description="Tipo de gráfico: bar, bar_horizontal, line, pie"),
    title: Optional[str] = Form(None, description="Título del gráfico (opcional)"),
    subtitle: Optional[str] = Form(None, description="Subtítulo del gráfico (opcional)"),
    source: Optional[str] = Form(None, description="Fuente de los datos (opcional)"),
    include_image: bool = Form(False, description="Incluir imagen en base64 (PNG)"),
):
    """
    Genera un gráfico profesional desde un archivo CSV
    
    **Parámetros:**
    - `file`: Archivo CSV válido
    - `chart_type`: Tipo de gráfico (bar, bar_horizontal, line, pie)
    - `title`: Título del gráfico (opcional)
    - `subtitle`: Subtítulo (opcional)
    - `source`: Fuente de los datos (opcional)
    - `include_image`: Si es True, incluye imagen PNG en base64
    
    **Retorna:**
    - Gráfico en formato JSON (Plotly)
    - Opcionalmente imagen en base64
    """
    # Validar archivo
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="El archivo debe tener un nombre válido"
        )
    
    file_extension = file.filename.split(".")[-1].lower() if "." in file.filename else ""
    if file_extension not in settings.allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Extensión no permitida. Extensiones válidas: {', '.join(settings.allowed_extensions)}"
        )
    
    # Validar tipo de gráfico
    try:
        chart_type_enum = ChartType(chart_type)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Tipo de gráfico inválido. Tipos válidos: {', '.join([ct.value for ct in ChartType])}"
        )
    
    # Verificar que el tipo de gráfico esté implementado
    supported_types = [ChartType.BAR, ChartType.BAR_HORIZONTAL, ChartType.LINE, ChartType.PIE]
    if chart_type_enum not in supported_types:
        raise HTTPException(
            status_code=400,
            detail=f"Tipo de gráfico '{chart_type}' aún no está implementado. Tipos disponibles: {', '.join([ct.value for ct in supported_types])}"
        )
    
    try:
        # Leer y validar archivo
        file_content = await file.read()
        
        if len(file_content) > settings.max_upload_size:
            raise HTTPException(
                status_code=400,
                detail=f"El archivo excede el tamaño máximo permitido de {settings.max_upload_size / 1024 / 1024:.1f}MB"
            )
        
        # Procesar CSV
        csv_info = await CSVParser.process_csv(file_content, file.filename)
        
        # Convertir a DataFrame
        df = await CSVParser.parse_csv(file_content, file.filename)
        CSVParser.validate_dataframe(df)
        
        # Generar gráfico
        fig = ChartGenerator.generate_chart(
            df=df,
            column_types=csv_info["column_types"],
            chart_type=chart_type_enum,
            title=title or "",
            subtitle=subtitle or "",
            source=source or "",
        )
        
        # Convertir a JSON y sanitizar arrays de NumPy
        chart_json = sanitize_plotly_dict(fig.to_dict())
        
        # Generar HTML si es necesario
        chart_html = fig.to_html(include_plotlyjs="cdn") if include_image else None
        
        # Generar imagen si se solicita (formato Instagram 1:1 por defecto)
        image_base64 = None
        if include_image:
            image_base64 = ChartGenerator.export_to_base64(
                fig, format="png", width=1200, height=800, instagram_format=True
            )
        
        # Metadata - asegurar que todos los valores sean serializables
        metadata = {
            "filename": str(file.filename) if file.filename else None,
            "total_rows": int(csv_info["total_rows"]),
            "total_columns": int(csv_info["total_columns"]),
            "columns": [str(col) for col in csv_info["columns"]],
        }
        
        return ChartResponse(
            chart_json=chart_json,
            chart_type=chart_type_enum,
            chart_html=chart_html,
            image_base64=image_base64,
            metadata=metadata,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado al generar el gráfico: {str(e)}"
        )


@router.post(
    "/from-text",
    response_model=ChartResponse,
    responses={
        200: {
            "model": ChartResponse,
            "description": "Gráfico generado exitosamente desde texto en lenguaje natural"
        },
        400: {
            "model": ErrorResponse,
            "description": "Error en la validación del texto o extracción de datos"
        },
        422: {
            "model": ErrorResponse,
            "description": "Error en el formato de datos"
        },
        500: {
            "model": ErrorResponse,
            "description": "Error interno del servidor"
        },
    },
    summary="Generar gráfico desde texto en lenguaje natural",
    description="""
    Endpoint para generar un gráfico profesional desde texto en lenguaje natural usando IA.
    
    **Funcionalidades:**
    - Extrae datos estructurados del texto usando IA
    - Infiere título, tipo de gráfico, categorías y valores
    - Genera gráfico con identidad visual Databeria
    - Retorna gráfico en formato JSON (Plotly)
    - Opcionalmente exporta a imagen (PNG base64)
    
    **Proveedores de IA soportados:**
    - `mock`: Parser básico para desarrollo (sin API key)
    - `openai`: OpenAI GPT (requiere AI_API_KEY)
    - `anthropic`: Anthropic Claude (requiere AI_API_KEY)
    
    **Ejemplos de texto válido:**
    - "Según INEI 2024, la informalidad laboral es: Lima 63%, Arequipa 54%, Cusco 71%"
    - "Las empresas más importantes por ingresos: Empresa A 100M, Empresa B 200M, Empresa C 150M"
    
    **Reglas estrictas:**
    - Solo extrae datos EXPLÍCITOS del texto
    - NO inventa valores ni categorías
    - Si hay ambigüedad → error controlado
    
    **Parámetros opcionales:**
    - `chart_type`: Forzar tipo de gráfico (sobrescribe la inferencia de IA)
    - `include_image`: Query parameter para incluir imagen en base64 (PNG)
    """,
)
async def generate_chart_from_text(
    request: TextToChartRequest,
    include_image: bool = Query(False, description="Incluir imagen en base64 (PNG)"),
):
    """
    Genera un gráfico profesional desde texto en lenguaje natural
    
    **Parámetros:**
    - `text`: Texto en lenguaje natural con datos
    - `chart_type`: Tipo de gráfico deseado (opcional, se infiere si no se especifica)
    - `include_image`: Si es True, incluye imagen PNG en base64
    
    **Retorna:**
    - Gráfico en formato JSON (Plotly)
    - Opcionalmente imagen en base64
    
    **Ejemplo de request:**
    ```json
    {
        "text": "Según INEI 2024, la informalidad laboral es: Lima 63%, Arequipa 54%, Cusco 71%",
        "chart_type": "bar"
    }
    ```
    """
    try:
        # Parsear texto con IA
        parsed_data = await TextParser.parse_text(request.text)
        
        # Usar chart_type del request si se especifica, sino usar el inferido por IA
        chart_type = request.chart_type if request.chart_type else parsed_data["chart_type"]
        
        # Generar gráfico usando el generador existente
        fig = ChartGenerator.generate_chart(
            df=parsed_data["df"],
            column_types=parsed_data["column_types"],
            chart_type=chart_type,
            title=parsed_data["title"] or "",
            subtitle=parsed_data.get("subtitle") or "",
            source=parsed_data.get("source") or "",
        )
        
        # Convertir a JSON y sanitizar arrays de NumPy
        chart_json = sanitize_plotly_dict(fig.to_dict())
        
        # Generar HTML si es necesario
        chart_html = fig.to_html(include_plotlyjs="cdn") if include_image else None
        
        # Generar imagen si se solicita (formato Instagram 1:1 por defecto)
        image_base64 = None
        if include_image:
            image_base64 = ChartGenerator.export_to_base64(
                fig, format="png", width=1200, height=800, instagram_format=True
            )
        
        # Metadata - asegurar que todos los valores sean serializables
        metadata = {
            "source": "text",
            "total_rows": int(len(parsed_data["df"])),
            "total_columns": int(len(parsed_data["df"].columns)),
            "columns": [str(col) for col in parsed_data["df"].columns],
            "chart_type_inferred": str(parsed_data["chart_type"].value),
            "chart_type_used": str(chart_type.value),
        }
        
        return ChartResponse(
            chart_json=chart_json,
            chart_type=chart_type,
            chart_html=chart_html,
            image_base64=image_base64,
            metadata=metadata,
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error inesperado al generar el gráfico desde texto: {str(e)}"
        )
