# API Propuestas de Renta - Documentación

## Endpoint: `/api/propuestas-renta/`

Este endpoint permite crear, listar, actualizar y eliminar propuestas de renta.

---

## 1. Crear una Propuesta de Renta

### Request
```http
POST /api/propuestas-renta/
Content-Type: application/json
Authorization: Bearer <token>
```

### Body
```json
{
  "contrato": 4,
  "renta_mensual_original": null,
  "renta_mensual_propuesta": 4720.00,
  "plazo_meses_original": 120,
  "plazo_meses_propuesta": 120,
  "total_original": null,
  "total_propuesta": 566400,
  "ahorro_porcentaje": null,
  "comision_negociador": 0,
  "tipo_moneda": "USD",
  "estado": "propuesta"
}
```

### Notas Importantes:
- **contrato**: ID del contrato (requerido)
- **renta_mensual_original**: Si es null, se obtiene del `monto_mensual` del contrato
- **total_original**: Si es null, se calcula como `renta_mensual_original × plazo_meses_original`
- **ahorro_porcentaje**: Si es null, se calcula automáticamente: `((total_original - total_propuesta) / total_original) × 100`
- **estado**: Puede ser "propuesta", "aceptada", "rechazada", "cancelada"
- Los valores numéricos pueden enviarse como string o número

### Response (201 Created)
```json
{
  "id": 1,
  "contrato": 4,
  "renta_mensual_original": 4720.00,
  "renta_mensual_propuesta": 4720.00,
  "plazo_meses_original": 120,
  "plazo_meses_propuesta": 120,
  "total_original": 566400.00,
  "total_propuesta": 566400.00,
  "ahorro_total": 0.00,
  "ahorro_porcentaje": 0.00,
  "comision_negociador": 0.00,
  "tipo_moneda": "USD",
  "estado": "propuesta",
  "creado_en": "2025-11-04T12:30:00Z",
  "actualizado_en": "2025-11-04T12:30:00Z"
}
```

---

## 2. Listar Propuestas de Renta

### Request
```http
GET /api/propuestas-renta/
Authorization: Bearer <token>
```

### Query Parameters (Opcionales)
- `contrato=<id>`: Filtrar por contrato
- `estado=<estado>`: Filtrar por estado (propuesta, aceptada, rechazada, cancelada)
- `tipo_moneda=<moneda>`: Filtrar por tipo de moneda (PEN, USD)
- `ordering=-creado_en`: Ordenar por campo
- `page=<numero>`: Paginación

### Response (200 OK)
```json
{
  "count": 1,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "contrato": 4,
      "contrato_arrendatario": "INVERSIONES ANA FLAVIA E.I.R.L.",
      "renta_mensual_propuesta": 4720.00,
      "total_propuesta": 566400.00,
      "ahorro_total": 0.00,
      "ahorro_porcentaje": 0.00,
      "comision_negociador": 0.00,
      "tipo_moneda": "USD",
      "estado": "propuesta",
      "creado_en": "2025-11-04T12:30:00Z"
    }
  ]
}
```

---

## 3. Obtener Detalles de una Propuesta

### Request
```http
GET /api/propuestas-renta/<id>/
Authorization: Bearer <token>
```

### Response (200 OK)
```json
{
  "id": 1,
  "contrato": 4,
  "renta_mensual_original": 4720.00,
  "renta_mensual_propuesta": 4720.00,
  "plazo_meses_original": 120,
  "plazo_meses_propuesta": 120,
  "total_original": 566400.00,
  "total_propuesta": 566400.00,
  "ahorro_total": 0.00,
  "ahorro_porcentaje": 0.00,
  "comision_negociador": 0.00,
  "tipo_moneda": "USD",
  "estado": "propuesta",
  "creado_en": "2025-11-04T12:30:00Z",
  "actualizado_en": "2025-11-04T12:30:00Z"
}
```

---

## 4. Aceptar una Propuesta

### Request
```http
POST /api/propuestas-renta/<id>/aceptar/
Content-Type: application/json
Authorization: Bearer <token>
```

### Body (Opcional)
```json
{
  "comentario": "Propuesta aceptada con éxito"
}
```

### Response (200 OK)
```json
{
  "id": 1,
  "contrato": 4,
  "renta_mensual_original": 4720.00,
  "renta_mensual_propuesta": 4720.00,
  "plazo_meses_original": 120,
  "plazo_meses_propuesta": 120,
  "total_original": 566400.00,
  "total_propuesta": 566400.00,
  "ahorro_total": 0.00,
  "ahorro_porcentaje": 0.00,
  "comision_negociador": 0.00,
  "tipo_moneda": "USD",
  "estado": "aceptada",
  "creado_en": "2025-11-04T12:30:00Z",
  "actualizado_en": "2025-11-04T12:35:00Z"
}
```

---

## 5. Rechazar una Propuesta

### Request
```http
POST /api/propuestas-renta/<id>/rechazar/
Content-Type: application/json
Authorization: Bearer <token>
```

### Body (Opcional)
```json
{
  "comentario": "La propuesta no se ajusta a los términos solicitados"
}
```

### Response (200 OK)
```json
{
  "id": 1,
  "estado": "rechazada",
  ...
}
```

---

## 6. Cancelar una Propuesta

### Request
```http
POST /api/propuestas-renta/<id>/cancelar/
Content-Type: application/json
Authorization: Bearer <token>
```

### Body (Opcional)
```json
{
  "comentario": "Propuesta cancelada"
}
```

### Response (200 OK)
```json
{
  "id": 1,
  "estado": "cancelada",
  ...
}
```

---

## 7. Obtener Historial de una Propuesta

### Request
```http
GET /api/propuestas-renta/<id>/historial/
Authorization: Bearer <token>
```

### Response (200 OK)
```json
[
  {
    "id": 1,
    "propuesta": 1,
    "tipo_cambio": "creacion",
    "estado_anterior": null,
    "estado_nuevo": null,
    "comentario": "Propuesta de renta creada",
    "usuario": 1,
    "usuario_nombre": "admin",
    "creado_en": "2025-11-04T12:30:00Z"
  },
  {
    "id": 2,
    "propuesta": 1,
    "tipo_cambio": "aceptacion",
    "estado_anterior": "propuesta",
    "estado_nuevo": "aceptada",
    "comentario": "Propuesta aceptada con éxito",
    "usuario": 1,
    "usuario_nombre": "admin",
    "creado_en": "2025-11-04T12:35:00Z"
  }
]
```

---

## 8. Obtener Estadísticas

### Request
```http
GET /api/propuestas-renta/estadisticas/
Authorization: Bearer <token>
```

### Response (200 OK)
```json
{
  "total_propuestas": 10,
  "propuestas_aceptadas": 5,
  "propuestas_rechazadas": 2,
  "propuestas_pendientes": 3,
  "ahorro_total": 50000.00,
  "comision_total": 5000.00
}
```

---

## 9. Agregar Tag a una Propuesta

### Request
```http
POST /api/propuestas-renta/<id>/agregar_tag/
Content-Type: application/json
Authorization: Bearer <token>
```

### Body
```json
{
  "tag_id": 1
}
```

### Response (201 Created o 200 OK)
```json
{
  "id": 1,
  "propuesta": 1,
  "tag": 1,
  "tag_nombre": "Prioritario",
  "tag_color": "#FF5733",
  "asignado_en": "2025-11-04T12:30:00Z"
}
```

---

## 10. Remover Tag de una Propuesta

### Request
```http
POST /api/propuestas-renta/<id>/remover_tag/
Content-Type: application/json
Authorization: Bearer <token>
```

### Body
```json
{
  "tag_id": 1
}
```

### Response (200 OK)
```json
{
  "mensaje": "Tag removido exitosamente"
}
```

---

## Modelos de Datos

### PropuestaRenta
```python
{
  "id": integer,
  "contrato": integer (FK),
  "renta_mensual_original": decimal,
  "renta_mensual_propuesta": decimal,
  "plazo_meses_original": integer,
  "plazo_meses_propuesta": integer,
  "total_original": decimal,
  "total_propuesta": decimal,
  "ahorro_total": decimal (calculated),
  "ahorro_porcentaje": decimal,
  "comision_negociador": decimal,
  "tipo_moneda": string ("PEN" | "USD"),
  "estado": string ("propuesta" | "aceptada" | "rechazada" | "cancelada"),
  "creado_en": datetime,
  "actualizado_en": datetime
}
```

---

## Códigos de Error

| Código | Descripción |
|--------|-------------|
| 200 | OK |
| 201 | Created |
| 400 | Bad Request |
| 404 | Not Found |
| 500 | Internal Server Error |

---

## Ejemplo Completo en cURL

```bash
# Crear propuesta
curl -X POST http://localhost:8000/api/propuestas-renta/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "contrato": 4,
    "renta_mensual_propuesta": 4720.00,
    "plazo_meses_original": 120,
    "plazo_meses_propuesta": 120,
    "total_propuesta": 566400,
    "comision_negociador": 0,
    "tipo_moneda": "USD",
    "estado": "propuesta"
  }'

# Listar propuestas
curl -X GET "http://localhost:8000/api/propuestas-renta/?contrato=4" \
  -H "Authorization: Bearer <token>"

# Aceptar propuesta
curl -X POST http://localhost:8000/api/propuestas-renta/1/aceptar/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"comentario": "Aceptada"}'

# Obtener historial
curl -X GET http://localhost:8000/api/propuestas-renta/1/historial/ \
  -H "Authorization: Bearer <token>"

# Ver estadísticas
curl -X GET http://localhost:8000/api/propuestas-renta/estadisticas/ \
  -H "Authorization: Bearer <token>"
```



















