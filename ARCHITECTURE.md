# 🏗️ Arquitectura Databeria

## 📋 Visión General

Databeria es una plataforma de generación automática de gráficos profesionales que transforma datos (CSV o texto natural) en visualizaciones consistentes con identidad visual estricta.

## 🗂️ Estructura del Proyecto

```
databeria/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI app principal
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── csv.py          # Endpoint /upload-csv
│   │   │   │   └── text.py         # Endpoint /text-to-chart
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py           # Configuración centralizada
│   │   │   └── styles.py           # Estilos Databeria centralizados
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── schemas.py          # Pydantic schemas
│   │   │   └── chart_types.py      # Tipos de gráficos
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── csv_parser.py       # Parser de CSV
│   │   │   ├── text_parser.py      # Parser de texto natural (IA)
│   │   │   ├── data_validator.py   # Validación de datos
│   │   │   └── chart_generator.py  # Generador de gráficos
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── dataframe.py        # Utilidades DataFrame
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── test_csv_parser.py
│   │   ├── test_text_parser.py
│   │   └── test_chart_generator.py
│   └── requirements.txt
├── frontend/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   └── templates/
│       ├── index.html
│       └── chart.html
├── docs/
│   └── API.md
├── .env.example
├── .gitignore
├── README.md
└── ARCHITECTURE.md
```

## 🔄 Flujo del Sistema

### 1. Entrada de Usuario
- **CSV**: Upload de archivo → Validación → Parsing
- **Texto Natural**: Input de texto → Parsing IA → Validación

### 2. Normalización de Datos
- Detección automática de tipos (categórico vs numérico)
- Limpieza de datos
- Estructuración en DataFrame

### 3. Validación Semántica
- Verificación de integridad
- Detección de ambigüedades
- Validación de esquema

### 4. Conversión a DataFrame
- Estructura tabular estandarizada
- Metadatos preservados

### 5. Aplicación de Estilo Databeria
- Paleta de colores
- Tipografía
- Espaciados
- Layout

### 6. Render del Gráfico
- Generación con Plotly/Vega-Lite
- Exportación (Web, Instagram, Reportes)

## 🧩 Componentes Principales

### Backend (FastAPI)

#### API Routes
- `POST /upload-csv`: Recibe CSV, devuelve gráfico
- `POST /text-to-chart`: Recibe texto, devuelve gráfico
- `GET /health`: Health check

#### Services

**CSV Parser**
- Lee archivo CSV
- Detecta tipos de columnas
- Valida estructura
- Retorna DataFrame validado

**Text Parser (IA)**
- Recibe texto natural
- Extrae datos estructurados
- Devuelve JSON válido:
  ```json
  {
    "columns": ["categoria", "valor"],
    "data": [["Lima", 63], ["Arequipa", 54]]
  }
  ```
- **Regla estricta**: No inventar datos, solo extraer explícitos

**Data Validator**
- Valida esquema de datos
- Detecta ambigüedades
- Verifica tipos

**Chart Generator**
- Recibe DataFrame + tipo de gráfico
- Aplica estilos Databeria
- Genera gráfico con Plotly/Vega-Lite
- Exporta en múltiples formatos

#### Core

**Config**
- Variables de entorno
- Configuración de IA
- Rutas y constantes

**Styles**
- Paleta de colores centralizada
- Configuración de tipografía
- Templates de gráficos
- **NO hardcode por gráfico**

### Frontend (HTML + Tailwind)

- Dashboard simple
- Upload de CSV
- Input de texto natural
- Preview de gráfico
- Exportación

## 🎨 Identidad Visual Databeria

### Paleta de Colores
```python
DATABERIA_COLORS = {
    "background": "#0F172A",
    "text_primary": "#E5E7EB",
    "text_secondary": "#94A3B8",
    "primary": "#38BDF8",
    "accent": "#22D3EE"
}
```

### Tipografía
- Sans serif moderna (Inter / IBM Plex Sans)
- Jerarquía: Título → Subtítulo → Labels → Fuente

### Estilo Gráfico
- Minimalista
- Sin bordes innecesarios
- Grid limpio
- Espacios amplios
- Inspiración: Statista, Bloomberg, Our World in Data

## 🔌 Integraciones

### Motor de IA
- API externa (OpenAI, Anthropic, etc.)
- O mockeado para desarrollo
- Endpoint configurable

### Visualización
- **Plotly** (recomendado): Más flexible, mejor para web
- **Vega-Lite**: Más declarativo, mejor para reportes

**Decisión**: Plotly por flexibilidad y exportación múltiple.

## 📊 Tipos de Gráficos Soportados

1. **Bar Chart** (vertical/horizontal)
2. **Line Chart**
3. **Pie Chart**
4. **Scatter Plot**
5. **Area Chart**

## 🔒 Validaciones y Reglas

### Text Parser
- ✅ Solo extraer datos explícitos
- ❌ No inventar valores
- ❌ No inferir datos no mencionados
- ✅ Si hay ambigüedad → error controlado
- ✅ Respuesta siempre JSON válido

### CSV Parser
- ✅ Detección automática de tipos
- ✅ Validación de estructura
- ✅ Manejo de errores descriptivos

## 🚀 Escalabilidad

- Arquitectura modular
- Servicios desacoplados
- Estilos centralizados
- Fácil agregar nuevos tipos de gráficos
- Preparado para producción

## 📝 Próximos Pasos

1. ✅ Arquitectura (este documento)
2. ⏳ Backend (FastAPI base)
3. ⏳ IA (Parser de texto)
4. ⏳ Gráficos (Generación con estilos)


