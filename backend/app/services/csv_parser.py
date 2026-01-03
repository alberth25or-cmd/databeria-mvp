"""
Servicio para procesamiento y validación de archivos CSV
"""
import pandas as pd
from io import BytesIO
from typing import Dict, List, Any, Tuple
from fastapi import HTTPException


class CSVParser:
    """
    Parser y validador de archivos CSV
    
    Responsabilidades:
    - Leer archivos CSV
    - Validar estructura mínima (2 columnas, 1 fila)
    - Inferir tipos de datos
    - Generar preview de datos
    """
    
    @staticmethod
    async def parse_csv(file_content: bytes, filename: str = "data.csv") -> pd.DataFrame:
        """
        Lee y parsea un archivo CSV desde bytes
        
        Args:
            file_content: Contenido del archivo en bytes
            filename: Nombre del archivo (para inferir encoding si es necesario)
            
        Returns:
            DataFrame de pandas con los datos
            
        Raises:
            HTTPException: Si el CSV no se puede leer o está mal formado
        """
        try:
            # Intentar leer el CSV
            # Usar diferentes encodings comunes si falla el primero
            encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
            df = None
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(
                        BytesIO(file_content),
                        encoding=encoding,
                        skipinitialspace=True,
                        on_bad_lines='skip'  # Saltar líneas mal formadas
                    )
                    break
                except UnicodeDecodeError:
                    continue
                except Exception as e:
                    # Si es otro error (no encoding), intentar con utf-8 y lanzar
                    if encoding == encodings[0]:
                        raise HTTPException(
                            status_code=400,
                            detail=f"Error al leer el archivo CSV: {str(e)}"
                        )
                    continue
            
            if df is None:
                raise HTTPException(
                    status_code=400,
                    detail="No se pudo leer el archivo CSV. Verifique el encoding del archivo."
                )
            
            # Limpiar nombres de columnas (eliminar espacios)
            df.columns = df.columns.str.strip()
            
            return df
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Error inesperado al procesar el CSV: {str(e)}"
            )
    
    @staticmethod
    def validate_dataframe(df: pd.DataFrame) -> None:
        """
        Valida que el DataFrame cumpla con los requisitos mínimos
        
        Requisitos:
        - Al menos 2 columnas
        - Al menos 1 fila de datos (sin contar header)
        
        Args:
            df: DataFrame a validar
            
        Raises:
            HTTPException: Si el DataFrame no cumple los requisitos
        """
        # Validar número de columnas
        if len(df.columns) < 2:
            raise HTTPException(
                status_code=400,
                detail="El CSV debe tener al menos 2 columnas para generar un gráfico"
            )
        
        # Validar número de filas
        if len(df) < 1:
            raise HTTPException(
                status_code=400,
                detail="El CSV debe tener al menos 1 fila de datos (sin contar el encabezado)"
            )
    
    @staticmethod
    def infer_column_types(df: pd.DataFrame) -> Dict[str, str]:
        """
        Infiere el tipo de datos de cada columna
        
        Tipos posibles:
        - 'numeric': Columnas numéricas (int, float)
        - 'categorical': Columnas categóricas (object, string, bool)
        - 'datetime': Columnas de fecha/hora
        
        Args:
            df: DataFrame a analizar
            
        Returns:
            Diccionario con nombre de columna -> tipo inferido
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
    
    @staticmethod
    def get_preview(df: pd.DataFrame, n_rows: int = 5) -> List[List[Any]]:
        """
        Obtiene un preview de las primeras n filas del DataFrame
        
        Args:
            df: DataFrame
            n_rows: Número de filas a incluir en el preview (default: 5)
            
        Returns:
            Lista de listas, donde cada lista interna es una fila
        """
        preview_df = df.head(n_rows)
        
        # Convertir a lista de listas
        # Reemplazar NaN por None para JSON
        preview = preview_df.fillna(None).values.tolist()
        
        return preview
    
    @staticmethod
    async def process_csv(file_content: bytes, filename: str = "data.csv") -> Dict[str, Any]:
        """
        Procesa un archivo CSV completo y retorna información estructurada
        
        Este método orquesta todo el proceso:
        1. Parsear CSV
        2. Validar estructura
        3. Inferir tipos
        4. Generar preview
        
        Args:
            file_content: Contenido del archivo en bytes
            filename: Nombre del archivo
            
        Returns:
            Diccionario con:
            - columns: Lista de nombres de columnas
            - column_types: Diccionario columna -> tipo
            - preview: Preview de las primeras 5 filas
            - total_rows: Número total de filas
            - total_columns: Número total de columnas
        """
        # 1. Parsear CSV
        df = await CSVParser.parse_csv(file_content, filename)
        
        # 2. Validar estructura
        CSVParser.validate_dataframe(df)
        
        # 3. Inferir tipos
        column_types = CSVParser.infer_column_types(df)
        
        # 4. Generar preview
        preview = CSVParser.get_preview(df, n_rows=5)
        
        return {
            "columns": list(df.columns),
            "column_types": column_types,
            "preview": preview,
            "total_rows": len(df),
            "total_columns": len(df.columns),
        }

