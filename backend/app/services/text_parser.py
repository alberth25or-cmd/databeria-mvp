"""
Servicio para parsear texto en lenguaje natural y convertirlo en datos estructurados
compatibles con el generador de gráficos Databeria
"""
import pandas as pd
from typing import Dict, Any
from fastapi import HTTPException

from app.services.ai_provider import get_ai_provider
from app.models.chart_types import ChartType


class TextParser:
    """
    Parser de texto en lenguaje natural a datos estructurados
    
    Responsabilidades:
    - Extraer datos del texto usando IA
    - Validar estructura de datos
    - Convertir a DataFrame compatible con generador de gráficos
    - Inferir tipos de columnas
    """
    
    @staticmethod
    async def parse_text(text: str) -> Dict[str, Any]:
        """
        Parsea texto en lenguaje natural y retorna datos estructurados
        
        Args:
            text: Texto en lenguaje natural con datos
            
        Returns:
            Diccionario con:
            - title: Título del gráfico
            - chart_type: Tipo de gráfico sugerido
            - df: DataFrame de pandas
            - column_types: Tipos de columnas inferidos
            - subtitle: Subtítulo (opcional)
            - source: Fuente (opcional)
            
        Raises:
            HTTPException: Si no se pueden extraer datos del texto
        """
        if not text or not text.strip():
            raise HTTPException(
                status_code=400,
                detail="El texto no puede estar vacío"
            )
        
        try:
            # Obtener proveedor de IA configurado
            ai_provider = get_ai_provider()
            
            # Parsear texto con IA
            parsed_data = await ai_provider.parse_text(text.strip())
            
            # Validar estructura mínima
            if "columns" not in parsed_data or "data" not in parsed_data:
                raise HTTPException(
                    status_code=400,
                    detail="No se pudieron extraer datos estructurados del texto"
                )
            
            if len(parsed_data["columns"]) < 2:
                raise HTTPException(
                    status_code=400,
                    detail="Se requieren al menos 2 columnas (categoría y valor)"
                )
            
            if not parsed_data["data"] or len(parsed_data["data"]) < 1:
                raise HTTPException(
                    status_code=400,
                    detail="No se encontraron datos en el texto"
                )
            
            # Validar que todas las filas tengan el mismo número de columnas
            expected_cols = len(parsed_data["columns"])
            for i, row in enumerate(parsed_data["data"]):
                if len(row) != expected_cols:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Fila {i+1} tiene {len(row)} columnas, se esperaban {expected_cols}"
                    )
            
            # Convertir a DataFrame
            df = pd.DataFrame(parsed_data["data"], columns=parsed_data["columns"])
            
            # Inferir tipos de columnas
            column_types = TextParser._infer_column_types(df)
            
            # Validar que haya al menos una columna categórica y una numérica
            has_categorical = any(t == "categorical" for t in column_types.values())
            has_numeric = any(t == "numeric" for t in column_types.values())
            
            if not has_categorical:
                raise HTTPException(
                    status_code=400,
                    detail="No se encontró ninguna columna categórica en los datos extraídos"
                )
            
            if not has_numeric:
                raise HTTPException(
                    status_code=400,
                    detail="No se encontró ninguna columna numérica en los datos extraídos"
                )
            
            # Validar y convertir chart_type
            chart_type_str = parsed_data.get("chart_type", "bar")
            try:
                chart_type = ChartType(chart_type_str)
            except ValueError:
                # Si el tipo sugerido no es válido, usar bar por defecto
                chart_type = ChartType.BAR
            
            return {
                "title": parsed_data.get("title", ""),
                "subtitle": parsed_data.get("subtitle"),
                "source": parsed_data.get("source"),
                "chart_type": chart_type,
                "df": df,
                "column_types": column_types,
            }
            
        except HTTPException:
            raise
        except ValueError as e:
            raise HTTPException(
                status_code=400,
                detail=str(e)
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error inesperado al parsear el texto: {str(e)}"
            )
    
    @staticmethod
    def _infer_column_types(df: pd.DataFrame) -> Dict[str, str]:
        """
        Infiere tipos de columnas del DataFrame
        
        Args:
            df: DataFrame
            
        Returns:
            Diccionario columna -> tipo (numeric, categorical, datetime)
        """
        column_types = {}
        
        for col in df.columns:
            dtype = df[col].dtype
            
            # Detectar numérico
            if pd.api.types.is_numeric_dtype(dtype):
                column_types[col] = "numeric"
            # Detectar datetime
            elif pd.api.types.is_datetime64_any_dtype(dtype):
                column_types[col] = "datetime"
            # Detectar categórico (object, string, bool)
            else:
                column_types[col] = "categorical"
        
        return column_types

