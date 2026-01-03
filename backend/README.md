# Backend Databeria

Backend FastAPI para la plataforma Databeria.

## 🚀 Inicio Rápido

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Configurar variables de entorno

Crear archivo `.env` en la raíz del proyecto (al mismo nivel que `backend/`):

```env
API_TITLE=Databeria API
API_VERSION=1.0.0
DEBUG=True
HOST=0.0.0.0
PORT=8000
AI_ENGINE=mock
```

### 3. Ejecutar servidor

```bash
# Opción 1: Usando el script run.py
python run.py

# Opción 2: Usando uvicorn directamente
uvicorn app.main:app --reload
```

### 4. Acceder a la documentación

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## 📁 Estructura

```
backend/
├── app/
│   ├── main.py              # Aplicación FastAPI principal
│   ├── api/
│   │   └── routes/
│   │       ├── csv.py       # Endpoint /upload-csv
│   │       └── text.py      # Endpoint /text-to-chart
│   ├── core/
│   │   ├── config.py        # Configuración desde .env
│   │   └── styles.py        # Estilos Databeria
│   ├── models/
│   │   └── schemas.py       # Schemas Pydantic
│   ├── services/            # Lógica de negocio (pendiente)
│   └── utils/               # Utilidades (pendiente)
├── tests/                   # Tests (pendiente)
├── requirements.txt
└── run.py
```

## 🔌 Endpoints

### GET `/`
Información básica de la API

### GET `/health`
Health check

### POST `/upload-csv`
Subir archivo CSV y generar gráfico
- **Status**: En desarrollo (retorna 501)

### POST `/text-to-chart`
Convertir texto en lenguaje natural a gráfico
- **Status**: En desarrollo (retorna 501)

## ⚙️ Configuración

Todas las configuraciones se cargan desde `.env` o variables de entorno.

Ver `app/core/config.py` para todas las opciones disponibles.

## 📝 Próximos Pasos

1. ✅ Estructura base del backend
2. ⏳ Implementar parser de CSV
3. ⏳ Implementar parser de texto (IA)
4. ⏳ Implementar generador de gráficos


