"""
Definiciones de tipos de gráficos
"""
from enum import Enum
from typing import Dict, Any


class ChartType(str, Enum):
    """Tipos de gráficos soportados por Databeria"""
    BAR = "bar"
    BAR_HORIZONTAL = "bar_horizontal"
    LINE = "line"
    PIE = "pie"
    SCATTER = "scatter"
    AREA = "area"


# Mapeo de tipos de gráficos a descripciones
CHART_TYPE_DESCRIPTIONS: Dict[str, str] = {
    ChartType.BAR: "Gráfico de barras vertical",
    ChartType.BAR_HORIZONTAL: "Gráfico de barras horizontal",
    ChartType.LINE: "Gráfico de líneas",
    ChartType.PIE: "Gráfico circular",
    ChartType.SCATTER: "Gráfico de dispersión",
    ChartType.AREA: "Gráfico de área",
}


def get_chart_type_description(chart_type: ChartType) -> str:
    """Retorna descripción de un tipo de gráfico"""
    return CHART_TYPE_DESCRIPTIONS.get(chart_type, "Gráfico desconocido")


