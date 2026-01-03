"""
Schemas Pydantic para validación de datos
"""
from pydantic import BaseModel, Field, validator
from typing import List, Literal, Optional, Any, Dict
from enum import Enum


class ChartType(str, Enum):
    """Tipos de gráficos soportados"""
    BAR = "bar"
    BAR_HORIZONTAL = "bar_horizontal"
    LINE = "line"
    PIE = "pie"
    SCATTER = "scatter"
    AREA = "area"


class TextToChartRequest(BaseModel):
    """Request para conversión de texto a gráfico"""
    text: str = Field(..., description="Texto en lenguaje natural con datos")
    chart_type: Optional[ChartType] = Field(None, description="Tipo de gráfico deseado (opcional, se infiere si no se especifica)")
    
    @validator("text")
    def text_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("El texto no puede estar vacío")
        return v.strip()


class CSVUploadRequest(BaseModel):
    """Request para upload de CSV"""
    chart_type: Optional[ChartType] = Field(None, description="Tipo de gráfico deseado")
    # El archivo se maneja separadamente en el endpoint


class CSVInfoResponse(BaseModel):
    """Response con información del CSV procesado"""
    columns: List[str] = Field(..., description="Nombres de las columnas del CSV")
    column_types: Dict[str, str] = Field(
        ..., 
        description="Tipos de datos inferidos para cada columna (numeric, categorical, datetime)"
    )
    preview: List[List[Any]] = Field(
        ..., 
        description="Preview de las primeras 5 filas del CSV"
    )
    total_rows: int = Field(..., description="Número total de filas en el CSV")
    total_columns: int = Field(..., description="Número total de columnas en el CSV")


class StructuredData(BaseModel):
    """Datos estructurados extraídos del texto o CSV"""
    columns: List[str] = Field(..., description="Nombres de las columnas")
    data: List[List[Any]] = Field(..., description="Datos en formato de lista de listas")
    title: Optional[str] = Field(None, description="Título del gráfico")
    subtitle: Optional[str] = Field(None, description="Subtítulo del gráfico")
    source: Optional[str] = Field(None, description="Fuente de los datos")
    
    @validator("columns")
    def columns_not_empty(cls, v):
        if not v or len(v) < 2:
            raise ValueError("Debe haber al menos 2 columnas")
        return v
    
    @validator("data")
    def data_matches_columns(cls, v, values):
        if "columns" in values and v:
            expected_cols = len(values["columns"])
            for row in v:
                if len(row) != expected_cols:
                    raise ValueError(f"Cada fila debe tener {expected_cols} elementos (columnas)")
        return v


class ChartResponse(BaseModel):
    """Response con gráfico generado"""
    chart_json: dict = Field(..., description="JSON del gráfico (Plotly)")
    chart_type: ChartType = Field(..., description="Tipo de gráfico generado")
    chart_html: Optional[str] = Field(None, description="HTML del gráfico para web (opcional)")
    image_base64: Optional[str] = Field(None, description="Imagen del gráfico en base64 (opcional, formato PNG)")
    metadata: dict = Field(default_factory=dict, description="Metadatos del gráfico")


class ErrorResponse(BaseModel):
    """Response de error"""
    error: str = Field(..., description="Mensaje de error")
    details: Optional[str] = Field(None, description="Detalles adicionales del error")
