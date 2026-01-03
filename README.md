# 📊 Databeria

Plataforma de generación automática de gráficos profesionales a partir de CSV o texto en lenguaje natural.

## 🎯 Características

- 📁 **Upload de CSV**: Genera gráficos desde archivos CSV
- 📝 **Texto Natural**: Convierte descripciones en lenguaje natural a gráficos
- 🎨 **Identidad Visual**: Estilos consistentes y profesionales
- 📤 **Exportación Múltiple**: Web, Instagram, Reportes

## 🏗️ Arquitectura

Ver [ARCHITECTURE.md](./ARCHITECTURE.md) para detalles completos.

## 🚀 Instalación

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# Instalar dependencias
pip install -r backend/requirements.txt
```

## ⚙️ Configuración

1. Copiar `.env.example` a `.env`
2. Configurar variables de entorno (especialmente `AI_API_KEY`)

## 🏃 Ejecución

```bash
# Desde la raíz del proyecto
cd backend
uvicorn app.main:app --reload
```

## 📚 Documentación

- **Arquitectura**: [ARCHITECTURE.md](./ARCHITECTURE.md)
- **API**: Ver `docs/API.md` (próximamente)

## 🧪 Desarrollo

Este proyecto se desarrolla en fases:

1. ✅ **Arquitectura** - Estructura y diseño
2. ✅ **Backend** - FastAPI base con endpoints
3. ⏳ **IA** - Parser de texto natural
4. ⏳ **Gráficos** - Generación con estilos

### Estado Actual

- ✅ Arquitectura completa
- ✅ Backend FastAPI funcional con:
  - Endpoint `/health`
  - Endpoint `/upload-csv` (estructura lista, lógica pendiente)
  - Endpoint `/text-to-chart` (estructura lista, lógica pendiente)
  - Swagger UI en `/docs`
  - Configuración desde `.env`
- ⏳ Parser de CSV (pendiente)
- ⏳ Parser de texto con IA (pendiente)
- ⏳ Generador de gráficos (pendiente)

## 📝 Licencia

Proyecto privado - Databeria

