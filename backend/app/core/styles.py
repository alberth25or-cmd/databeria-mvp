"""
Estilos centralizados de Databeria
NO hardcodear estilos por gráfico - usar este módulo
"""
from typing import Dict, Any


# Paleta de colores Databeria
DATABERIA_COLORS = {
    "background": "#0F172A",
    "text_primary": "#E5E7EB",
    "text_secondary": "#94A3B8",
    "primary": "#38BDF8",
    "accent": "#22D3EE",
}

# Tipografía
DATABERIA_TYPOGRAPHY = {
    "font_family": "Inter, system-ui, -apple-system, sans-serif",
    "title_size": 24,
    "subtitle_size": 16,
    "label_size": 14,
    "source_size": 12,
}

# Espaciados
DATABERIA_SPACING = {
    "margin_top": 60,
    "margin_bottom": 40,
    "margin_left": 80,
    "margin_right": 40,
    "padding": 20,
}

# Configuración de gráfico base
def get_base_chart_config() -> Dict[str, Any]:
    """
    Retorna configuración base para todos los gráficos Databeria
    Todos los gráficos deben usar esta configuración como base
    """
    return {
        "layout": {
            "paper_bgcolor": DATABERIA_COLORS["background"],
            "plot_bgcolor": DATABERIA_COLORS["background"],
            "font": {
                "family": DATABERIA_TYPOGRAPHY["font_family"],
                "color": DATABERIA_COLORS["text_primary"],
                "size": DATABERIA_TYPOGRAPHY["label_size"],
            },
            "margin": {
                "t": DATABERIA_SPACING["margin_top"],
                "b": DATABERIA_SPACING["margin_bottom"],
                "l": DATABERIA_SPACING["margin_left"],
                "r": DATABERIA_SPACING["margin_right"],
            },
            "xaxis": {
                "gridcolor": DATABERIA_COLORS["text_secondary"],
                "gridwidth": 1,
                "showgrid": True,
                "tickfont": {
                    "color": DATABERIA_COLORS["text_secondary"],
                    "size": DATABERIA_TYPOGRAPHY["label_size"],
                },
            },
            "yaxis": {
                "gridcolor": DATABERIA_COLORS["text_secondary"],
                "gridwidth": 1,
                "showgrid": True,
                "tickfont": {
                    "color": DATABERIA_COLORS["text_secondary"],
                    "size": DATABERIA_TYPOGRAPHY["label_size"],
                },
            },
        }
    }


def get_title_config(title: str, subtitle: str = "", source: str = "") -> Dict[str, Any]:
    """
    Genera configuración de título, subtítulo y fuente
    """
    title_config = {
        "title": {
            "text": title,
            "font": {
                "size": DATABERIA_TYPOGRAPHY["title_size"],
                "color": DATABERIA_COLORS["text_primary"],
            },
            "x": 0.5,
            "xanchor": "center",
        }
    }
    
    if subtitle:
        title_config["title"]["text"] = f"{title}<br><sub>{subtitle}</sub>"
    
    if source:
        title_config["annotations"] = [{
            "text": f"Fuente: {source}",
            "x": 1,
            "y": -0.15,
            "xref": "paper",
            "yref": "paper",
            "xanchor": "right",
            "yanchor": "top",
            "font": {
                "size": DATABERIA_TYPOGRAPHY["source_size"],
                "color": DATABERIA_COLORS["text_secondary"],
            },
            "showarrow": False,
        }]
    
    return title_config


def get_color_palette(n_colors: int) -> list[str]:
    """
    Genera paleta de colores Databeria para n elementos
    Usa gradiente entre primary y accent con interpolación mejorada
    
    Args:
        n_colors: Número de colores necesarios
        
    Returns:
        Lista de colores en formato hexadecimal
    """
    if n_colors == 1:
        return [DATABERIA_COLORS["primary"]]
    
    # Interpolación mejorada entre primary (#38BDF8) y accent (#22D3EE)
    primary_rgb = (56, 189, 248)  # #38BDF8
    accent_rgb = (34, 211, 238)   # #22D3EE
    
    colors = []
    for i in range(n_colors):
        if n_colors == 1:
            ratio = 0
        else:
            ratio = i / (n_colors - 1) if n_colors > 1 else 0
        
        # Interpolación lineal entre primary y accent
        r = int(primary_rgb[0] + (accent_rgb[0] - primary_rgb[0]) * ratio)
        g = int(primary_rgb[1] + (accent_rgb[1] - primary_rgb[1]) * ratio)
        b = int(primary_rgb[2] + (accent_rgb[2] - primary_rgb[2]) * ratio)
        
        color_hex = f"#{r:02x}{g:02x}{b:02x}"
        colors.append(color_hex)
    
    return colors


