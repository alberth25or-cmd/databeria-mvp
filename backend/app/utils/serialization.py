"""
Utilidades para serialización JSON
Convierte arrays de NumPy y otros tipos no serializables a tipos JSON válidos
"""
import numpy as np
from typing import Any, Dict, List


def convert_numpy_types(obj: Any) -> Any:
    """
    Convierte recursivamente arrays de NumPy y otros tipos no serializables
    a tipos JSON válidos (list, int, float, str, bool, None)
    
    Args:
        obj: Objeto a convertir (puede ser dict, list, array de NumPy, etc.)
        
    Returns:
        Objeto convertido a tipos JSON serializables
    """
    # Array de NumPy
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    
    # Tipos escalares de NumPy
    if isinstance(obj, (np.integer, np.floating)):
        return obj.item()  # Convierte a tipo Python nativo
    
    if isinstance(obj, np.bool_):
        return bool(obj)
    
    # Dict - convertir recursivamente
    if isinstance(obj, dict):
        return {key: convert_numpy_types(value) for key, value in obj.items()}
    
    # List/Tuple - convertir recursivamente
    if isinstance(obj, (list, tuple)):
        return [convert_numpy_types(item) for item in obj]
    
    # Tipos JSON nativos - retornar tal cual
    if isinstance(obj, (str, int, float, bool, type(None))):
        return obj
    
    # Para cualquier otro tipo, intentar convertir a string
    # (último recurso)
    try:
        return str(obj)
    except:
        return None


def sanitize_plotly_dict(plotly_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Sanitiza un diccionario de Plotly para asegurar que sea JSON serializable
    
    Args:
        plotly_dict: Diccionario retornado por fig.to_dict()
        
    Returns:
        Diccionario con todos los arrays de NumPy convertidos a listas
    """
    return convert_numpy_types(plotly_dict)

