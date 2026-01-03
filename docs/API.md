# 📡 API Documentation - Databeria

## Base URL

```
http://localhost:8000
```

## Endpoints

### Health Check

**GET** `/health`

Retorna el estado de la API.

**Response:**
```json
{
  "status": "healthy"
}
```

---

### Upload CSV

**POST** `/upload-csv`

Sube un archivo CSV y genera un gráfico.

**Request:**
- Content-Type: `multipart/form-data`
- Body:
  - `file`: Archivo CSV (requerido)
  - `chart_type`: Tipo de gráfico (opcional): `bar`, `bar_horizontal`, `line`, `pie`, `scatter`, `area`

**Response:**
```json
{
  "chart_html": "<div>...</div>",
  "chart_json": {...},
  "chart_type": "bar",
  "metadata": {}
}
```

---

### Text to Chart

**POST** `/text-to-chart`

Convierte texto en lenguaje natural a gráfico.

**Request:**
```json
{
  "text": "Según INEI 2024, la informalidad laboral es: Lima 63%, Arequipa 54%, Cusco 71%.",
  "chart_type": "bar"
}
```

**Response:**
```json
{
  "chart_html": "<div>...</div>",
  "chart_json": {...},
  "chart_type": "bar",
  "metadata": {}
}
```

---

## Error Responses

Todos los endpoints pueden retornar errores en el siguiente formato:

```json
{
  "error": "Mensaje de error",
  "details": "Detalles adicionales (opcional)"
}
```

**Status Codes:**
- `200`: Éxito
- `400`: Bad Request (datos inválidos)
- `422`: Unprocessable Entity (validación fallida)
- `500`: Internal Server Error

---

*Documentación completa pendiente de implementación*


