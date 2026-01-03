"""
Proveedor de IA configurable para parsing de texto
Soporta múltiples proveedores: mock, OpenAI, Anthropic
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import json
from app.core.config import settings


class AIProvider(ABC):
    """
    Interfaz abstracta para proveedores de IA
    """
    
    @abstractmethod
    async def parse_text(self, text: str) -> Dict[str, Any]:
        """
        Parsea texto en lenguaje natural y extrae datos estructurados
        
        Args:
            text: Texto en lenguaje natural
            
        Returns:
            Diccionario con datos estructurados:
            {
                "title": str,
                "chart_type": str,
                "columns": List[str],
                "data": List[List[Any]],
                "subtitle": Optional[str],
                "source": Optional[str]
            }
        """
        pass


class MockAIProvider(AIProvider):
    """
    Proveedor mock para desarrollo y testing
    Extrae datos básicos de patrones comunes en español
    """
    
    async def parse_text(self, text: str) -> Dict[str, Any]:
        """
        Parser mock que extrae datos de patrones comunes
        
        Ejemplos soportados:
        - "Lima 63%, Arequipa 54%, Cusco 71%"
        - "Empresa A: 100, Empresa B: 200"
        """
        import re
        
        # Detectar si hay porcentajes
        percentage_pattern = r'([A-Za-zÁÉÍÓÚáéíóúñÑ\s]+)\s*:?\s*(\d+(?:\.\d+)?)%'
        matches = re.findall(percentage_pattern, text)
        
        if matches:
            # Extraer categorías y valores
            categories = []
            values = []
            for match in matches:
                category = match[0].strip()
                value = float(match[1])
                categories.append(category)
                values.append(value)
            
            # Inferir título
            title = self._extract_title(text) or "Datos extraídos"
            
            # Inferir tipo de gráfico
            chart_type = self._infer_chart_type(text, len(categories))
            
            return {
                "title": title,
                "chart_type": chart_type,
                "columns": ["categoria", "valor"],
                "data": [[cat, val] for cat, val in zip(categories, values)],
                "subtitle": None,
                "source": self._extract_source(text),
            }
        
        # Patrón alternativo: "X: Y" o "X - Y" (con números grandes, millones, etc.)
        # Patrón mejorado que maneja "M" (millones), "B" (billones), "K" (miles)
        pattern = r'([A-Za-zÁÉÍÓÚáéíóúñÑ0-9\s]+?)\s*[:-]\s*(\d+(?:\.\d+)?)\s*([MBK]?)'
        matches = re.findall(pattern, text)
        
        if matches:
            categories = []
            values = []
            for match in matches:
                category = match[0].strip()
                value = float(match[1])
                multiplier = match[2].upper()
                
                # Convertir a millones si tiene M, billones si tiene B, miles si tiene K
                if multiplier == 'M':
                    value = value * 1000000
                elif multiplier == 'B':
                    value = value * 1000000000
                elif multiplier == 'K':
                    value = value * 1000
                
                categories.append(category)
                values.append(value)
            
            title = self._extract_title(text) or "Datos extraídos"
            chart_type = self._infer_chart_type(text, len(categories))
            
            return {
                "title": title,
                "chart_type": chart_type,
                "columns": ["categoria", "valor"],
                "data": [[cat, val] for cat, val in zip(categories, values)],
                "subtitle": None,
                "source": self._extract_source(text),
            }
        
        # Si no se puede parsear, lanzar error descriptivo
        raise ValueError(
            "No se pudieron extraer datos numéricos del texto. "
            "El texto debe incluir categorías y valores numéricos explícitos. "
            "Ejemplos válidos:\n"
            "- 'Lima 63%, Arequipa 54%, Cusco 71%'\n"
            "- 'Apple: 394B, Microsoft: 211B, Alphabet: 307B'\n"
            "- 'Empresa A: 100, Empresa B: 200'\n\n"
            "El texto proporcionado no contiene datos numéricos estructurados."
        )
    
    def _extract_title(self, text: str) -> Optional[str]:
        """Extrae título del texto si es posible"""
        # Buscar frases que parezcan títulos al inicio
        sentences = text.split('.')
        if sentences:
            first_sentence = sentences[0].strip()
            # Si la primera oración es descriptiva y no contiene datos numéricos, usarla como título
            if len(first_sentence) > 10 and len(first_sentence) < 100:
                # Verificar que no sea solo datos (debe tener palabras descriptivas)
                import re
                has_numbers = bool(re.search(r'\d', first_sentence))
                if not has_numbers or len(first_sentence.split()) > 3:
                    return first_sentence
        
        # Buscar patrones de título comunes
        title_patterns = [
            r'^(Top \d+[^:]+)',
            r'^([^:]+por[^:]+)',
            r'^(Las? [^:]+más[^:]+)',
        ]
        import re
        for pattern in title_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _infer_chart_type(self, text: str, n_items: int) -> str:
        """Infiere el tipo de gráfico más apropiado"""
        text_lower = text.lower()
        
        # Palabras clave para tipos de gráficos
        if "tendencia" in text_lower or "evolución" in text_lower or "año" in text_lower:
            return "line"
        if "porcentaje" in text_lower or "distribución" in text_lower or n_items <= 5:
            return "pie"
        return "bar"
    
    def _extract_source(self, text: str) -> Optional[str]:
        """Extrae fuente del texto si está presente"""
        # Buscar patrones como "Según X" o "Fuente: X"
        import re
        source_patterns = [
            r'según\s+([A-Z][A-Za-z\s]+)',
            r'fuente[:\s]+([A-Z][A-Za-z\s]+)',
            r'INEI',
            r'INEI\s+(\d{4})',
        ]
        
        for pattern in source_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1) if match.groups() else "INEI"
        
        return None


class OpenAIProvider(AIProvider):
    """
    Proveedor usando OpenAI API
    """
    
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.api_key = api_key
        self.model = model
    
    async def parse_text(self, text: str) -> Dict[str, Any]:
        """
        Usa OpenAI para parsear texto y extraer datos estructurados
        """
        try:
            from openai import OpenAI
            
            client = OpenAI(api_key=self.api_key)
            
            # Prompt estricto para extraer solo datos explícitos
            prompt = f"""Extrae datos estructurados del siguiente texto en lenguaje natural.

REGLAS ESTRICTAS:
1. Solo extrae datos EXPLÍCITOS mencionados en el texto
2. NO inventes valores ni categorías
3. Si hay ambigüedad, indica que no se puede extraer
4. Retorna SOLO un JSON válido con este formato exacto:
{{
    "title": "título del gráfico",
    "chart_type": "bar|line|pie",
    "columns": ["categoria", "valor"],
    "data": [["categoria1", valor1], ["categoria2", valor2]],
    "subtitle": "subtítulo opcional",
    "source": "fuente opcional"
}}

Texto a parsear:
{text}

Respuesta (solo JSON, sin explicaciones):"""

            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Eres un asistente que extrae datos estructurados de texto. Solo retornas JSON válido, sin explicaciones."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,  # Baja temperatura para respuestas más deterministas
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            result = json.loads(result_text)
            
            # Validar estructura
            if "columns" not in result or "data" not in result:
                raise ValueError("La respuesta de la IA no tiene el formato esperado")
            
            return result
            
        except ImportError:
            raise ValueError("OpenAI no está instalado. Ejecuta: pip install openai")
        except Exception as e:
            raise ValueError(f"Error al parsear con OpenAI: {str(e)}")


class AnthropicProvider(AIProvider):
    """
    Proveedor usando Anthropic (Claude) API
    """
    
    def __init__(self, api_key: str, model: str = "claude-3-haiku-20240307"):
        self.api_key = api_key
        self.model = model
    
    async def parse_text(self, text: str) -> Dict[str, Any]:
        """
        Usa Anthropic para parsear texto y extraer datos estructurados
        """
        try:
            from anthropic import Anthropic
            
            client = Anthropic(api_key=self.api_key)
            
            prompt = f"""Extrae datos estructurados del siguiente texto en lenguaje natural.

REGLAS ESTRICTAS:
1. Solo extrae datos EXPLÍCITOS mencionados en el texto
2. NO inventes valores ni categorías
3. Si hay ambigüedad, indica que no se puede extraer
4. Retorna SOLO un JSON válido con este formato exacto:
{{
    "title": "título del gráfico",
    "chart_type": "bar|line|pie",
    "columns": ["categoria", "valor"],
    "data": [["categoria1", valor1], ["categoria2", valor2]],
    "subtitle": "subtítulo opcional",
    "source": "fuente opcional"
}}

Texto a parsear:
{text}

Respuesta (solo JSON, sin explicaciones):"""

            message = client.messages.create(
                model=self.model,
                max_tokens=1024,
                temperature=0.1,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            result_text = message.content[0].text
            result = json.loads(result_text)
            
            # Validar estructura
            if "columns" not in result or "data" not in result:
                raise ValueError("La respuesta de la IA no tiene el formato esperado")
            
            return result
            
        except ImportError:
            raise ValueError("Anthropic no está instalado. Ejecuta: pip install anthropic")
        except Exception as e:
            raise ValueError(f"Error al parsear con Anthropic: {str(e)}")


def get_ai_provider() -> AIProvider:
    """
    Factory function para obtener el proveedor de IA configurado
    
    Returns:
        Instancia del proveedor de IA según configuración
    """
    engine = settings.ai_engine.lower()
    
    if engine == "mock":
        return MockAIProvider()
    elif engine == "openai":
        if not settings.ai_api_key:
            raise ValueError("AI_API_KEY no está configurada en .env")
        return OpenAIProvider(settings.ai_api_key, settings.ai_model)
    elif engine == "anthropic":
        if not settings.ai_api_key:
            raise ValueError("AI_API_KEY no está configurada en .env")
        return AnthropicProvider(settings.ai_api_key, settings.ai_model)
    else:
        raise ValueError(f"Proveedor de IA desconocido: {engine}. Use 'mock', 'openai' o 'anthropic'")

