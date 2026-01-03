"""
Generador de gráficos profesionales con Plotly
Aplica identidad visual Databeria de forma consistente
"""
import plotly.graph_objects as go
import pandas as pd
from typing import Dict, Any, Optional, Tuple
import base64

from app.core.styles import (
    DATABERIA_COLORS,
    DATABERIA_TYPOGRAPHY,
    DATABERIA_SPACING,
    get_base_chart_config,
    get_title_config,
    get_color_palette,
)
from app.models.chart_types import ChartType
from fastapi import HTTPException


class ChartGenerator:
    """
    Generador de gráficos profesionales con identidad visual Databeria
    
    Características:
    - Tema Databeria consistente
    - Soporte para múltiples tipos de gráficos
    - Exportación a imagen (PNG/SVG)
    - Diseño preparado para web e Instagram
    """
    
    @staticmethod
    def _apply_databeria_theme(fig: go.Figure, title: str = "", subtitle: str = "", source: str = "") -> go.Figure:
        """
        Aplica el tema Databeria a un gráfico de Plotly
        
        Args:
            fig: Figura de Plotly
            title: Título del gráfico
            subtitle: Subtítulo (opcional)
            source: Fuente de los datos (opcional)
            
        Returns:
            Figura con tema Databeria aplicado
        """
        # Obtener configuración base
        base_config = get_base_chart_config()
        
        # Aplicar configuración base al layout
        fig.update_layout(**base_config["layout"])
        
        # Aplicar título y fuente
        if title:
            title_config = get_title_config(title, subtitle, source)
            fig.update_layout(**title_config)
        
        # Configuración adicional para estilo moderno
        fig.update_layout(
            # Sin bordes innecesarios
            showlegend=True,
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                bordercolor="rgba(0,0,0,0)",
                font=dict(
                    color=DATABERIA_COLORS["text_primary"],
                    size=DATABERIA_TYPOGRAPHY["label_size"],
                ),
            ),
            # Grid limpio y sutil
            xaxis=dict(
                showline=True,
                linecolor=DATABERIA_COLORS["text_secondary"],
                linewidth=1,
                zeroline=False,
            ),
            yaxis=dict(
                showline=True,
                linecolor=DATABERIA_COLORS["text_secondary"],
                linewidth=1,
                zeroline=False,
            ),
            # Hover template moderno
            hovermode="x unified",
        )
        
        return fig
    
    @staticmethod
    def _detect_columns(df: pd.DataFrame, column_types: Dict[str, str]) -> Tuple[str, str]:
        """
        Detecta automáticamente qué columnas usar para el gráfico
        
        Args:
            df: DataFrame
            column_types: Diccionario con tipos de columnas
            
        Returns:
            Tupla (categorical_column, numeric_column)
        """
        categorical_cols = [col for col, col_type in column_types.items() if col_type == "categorical"]
        numeric_cols = [col for col, col_type in column_types.items() if col_type == "numeric"]
        
        if not categorical_cols or not numeric_cols:
            raise HTTPException(
                status_code=400,
                detail="El CSV debe tener al menos una columna categórica y una numérica"
            )
        
        # Usar la primera columna categórica y la primera numérica
        return categorical_cols[0], numeric_cols[0]
    
    @staticmethod
    def generate_bar_chart(
        df: pd.DataFrame,
        column_types: Dict[str, str],
        title: str = "",
        subtitle: str = "",
        source: str = "",
        horizontal: bool = False,
    ) -> go.Figure:
        """
        Genera un gráfico de barras con estilo Databeria
        
        Args:
            df: DataFrame con los datos
            column_types: Tipos de columnas
            title: Título del gráfico
            subtitle: Subtítulo
            source: Fuente de los datos
            horizontal: Si es True, barras horizontales
            
        Returns:
            Figura de Plotly con gráfico de barras
        """
        # Detectar columnas
        cat_col, num_col = ChartGenerator._detect_columns(df, column_types)
        
        # Crear gráfico de barras
        if horizontal:
            fig = go.Figure(
                data=[
                    go.Bar(
                        y=df[cat_col].tolist(),  # Convertir a lista para evitar arrays NumPy
                        x=df[num_col].tolist(),  # Convertir a lista para evitar arrays NumPy
                        orientation="h",
                        marker=dict(
                            color=DATABERIA_COLORS["primary"],
                            line=dict(width=0),  # Sin bordes
                        ),
                        text=df[num_col].tolist(),  # Convertir a lista
                        textposition="outside",
                        hovertemplate=f"<b>%{{y}}</b><br>{num_col}: %{{x}}<extra></extra>",
                    )
                ]
            )
            fig.update_layout(
                xaxis_title=num_col,
                yaxis_title=cat_col,
            )
        else:
            fig = go.Figure(
                data=[
                    go.Bar(
                        x=df[cat_col].tolist(),  # Convertir a lista para evitar arrays NumPy
                        y=df[num_col].tolist(),  # Convertir a lista para evitar arrays NumPy
                        marker=dict(
                            color=DATABERIA_COLORS["primary"],
                            line=dict(width=0),  # Sin bordes
                        ),
                        text=df[num_col].tolist(),  # Convertir a lista
                        textposition="outside",
                        hovertemplate=f"<b>%{{x}}</b><br>{num_col}: %{{y}}<extra></extra>",
                    )
                ]
            )
            fig.update_layout(
                xaxis_title=cat_col,
                yaxis_title=num_col,
            )
        
        # Aplicar tema Databeria
        fig = ChartGenerator._apply_databeria_theme(fig, title, subtitle, source)
        
        return fig
    
    @staticmethod
    def generate_line_chart(
        df: pd.DataFrame,
        column_types: Dict[str, str],
        title: str = "",
        subtitle: str = "",
        source: str = "",
    ) -> go.Figure:
        """
        Genera un gráfico de líneas con estilo Databeria
        
        Args:
            df: DataFrame con los datos
            column_types: Tipos de columnas
            title: Título del gráfico
            subtitle: Subtítulo
            source: Fuente de los datos
            
        Returns:
            Figura de Plotly con gráfico de líneas
        """
        # Detectar columnas
        cat_col, num_col = ChartGenerator._detect_columns(df, column_types)
        
        # Ordenar por columna categórica si es posible
        try:
            df_sorted = df.sort_values(by=cat_col)
        except:
            df_sorted = df
        
        # Crear gráfico de líneas
        fig = go.Figure(
            data=[
                go.Scatter(
                    x=df_sorted[cat_col].tolist(),  # Convertir a lista para evitar arrays NumPy
                    y=df_sorted[num_col].tolist(),  # Convertir a lista para evitar arrays NumPy
                    mode="lines+markers",
                    line=dict(
                        color=DATABERIA_COLORS["primary"],
                        width=3,
                    ),
                    marker=dict(
                        color=DATABERIA_COLORS["accent"],
                        size=8,
                        line=dict(width=2, color=DATABERIA_COLORS["background"]),
                    ),
                    hovertemplate=f"<b>%{{x}}</b><br>{num_col}: %{{y}}<extra></extra>",
                )
            ]
        )
        
        fig.update_layout(
            xaxis_title=cat_col,
            yaxis_title=num_col,
        )
        
        # Aplicar tema Databeria
        fig = ChartGenerator._apply_databeria_theme(fig, title, subtitle, source)
        
        return fig
    
    @staticmethod
    def generate_pie_chart(
        df: pd.DataFrame,
        column_types: Dict[str, str],
        title: str = "",
        subtitle: str = "",
        source: str = "",
    ) -> go.Figure:
        """
        Genera un gráfico circular (pie) con estilo Databeria
        
        Args:
            df: DataFrame con los datos
            column_types: Tipos de columnas
            title: Título del gráfico
            subtitle: Subtítulo
            source: Fuente de los datos
            
        Returns:
            Figura de Plotly con gráfico circular
        """
        # Detectar columnas
        cat_col, num_col = ChartGenerator._detect_columns(df, column_types)
        
        # Obtener paleta de colores
        n_colors = len(df)
        colors = get_color_palette(n_colors)
        
        # Crear gráfico circular
        fig = go.Figure(
            data=[
                go.Pie(
                    labels=df[cat_col].tolist(),  # Convertir a lista para evitar arrays NumPy
                    values=df[num_col].tolist(),  # Convertir a lista para evitar arrays NumPy
                    marker=dict(
                        colors=colors,
                        line=dict(width=2, color=DATABERIA_COLORS["background"]),
                    ),
                    textinfo="label+percent",
                    textposition="outside",
                    hovertemplate=f"<b>%{{label}}</b><br>{num_col}: %{{value}} (%{{percent}})<extra></extra>",
                )
            ]
        )
        
        # Aplicar tema Databeria
        fig = ChartGenerator._apply_databeria_theme(fig, title, subtitle, source)
        
        # Configuración específica para pie chart
        fig.update_layout(
            showlegend=True,
            legend=dict(
                orientation="v",
                yanchor="middle",
                y=0.5,
                xanchor="left",
                x=1.1,
            ),
        )
        
        return fig
    
    @staticmethod
    def generate_chart(
        df: pd.DataFrame,
        column_types: Dict[str, str],
        chart_type: ChartType,
        title: str = "",
        subtitle: str = "",
        source: str = "",
    ) -> go.Figure:
        """
        Método principal para generar gráficos
        
        Args:
            df: DataFrame con los datos
            column_types: Tipos de columnas
            chart_type: Tipo de gráfico a generar
            title: Título del gráfico
            subtitle: Subtítulo
            source: Fuente de los datos
            
        Returns:
            Figura de Plotly con el gráfico generado
        """
        if chart_type == ChartType.BAR:
            return ChartGenerator.generate_bar_chart(df, column_types, title, subtitle, source, horizontal=False)
        elif chart_type == ChartType.BAR_HORIZONTAL:
            return ChartGenerator.generate_bar_chart(df, column_types, title, subtitle, source, horizontal=True)
        elif chart_type == ChartType.LINE:
            return ChartGenerator.generate_line_chart(df, column_types, title, subtitle, source)
        elif chart_type == ChartType.PIE:
            return ChartGenerator.generate_pie_chart(df, column_types, title, subtitle, source)
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Tipo de gráfico '{chart_type}' no implementado aún"
            )
    
    @staticmethod
    def export_to_image(
        fig: go.Figure, 
        format: str = "png", 
        width: int = 1200, 
        height: int = 800,
        instagram_format: bool = False
    ) -> bytes:
        """
        Exporta un gráfico a imagen (PNG o SVG)
        
        Args:
            fig: Figura de Plotly
            format: Formato de imagen ('png' o 'svg')
            width: Ancho en píxeles
            height: Alto en píxeles
            instagram_format: Si es True, usa formato 1:1 (1080x1080) para Instagram
            
        Returns:
            Bytes de la imagen
        """
        # Formato Instagram: 1:1 (1080x1080)
        if instagram_format:
            width = 1080
            height = 1080
            # Ajustar márgenes para formato cuadrado
            fig.update_layout(
                margin=dict(
                    t=80,  # Más espacio arriba para título
                    b=60,
                    l=100,
                    r=60,
                )
            )
        
        if format.lower() == "png":
            return fig.to_image(format="png", width=width, height=height, scale=2)
        elif format.lower() == "svg":
            return fig.to_image(format="svg", width=width, height=height)
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Formato de imagen no soportado: {format}. Use 'png' o 'svg'"
            )
    
    @staticmethod
    def export_to_base64(
        fig: go.Figure, 
        format: str = "png", 
        width: int = 1200, 
        height: int = 800,
        instagram_format: bool = False
    ) -> str:
        """
        Exporta un gráfico a base64 string
        
        Args:
            fig: Figura de Plotly
            format: Formato de imagen ('png' o 'svg')
            width: Ancho en píxeles
            height: Alto en píxeles
            instagram_format: Si es True, usa formato 1:1 (1080x1080) para Instagram
            
        Returns:
            String base64 de la imagen
        """
        image_bytes = ChartGenerator.export_to_image(fig, format, width, height, instagram_format)
        return base64.b64encode(image_bytes).decode("utf-8")

