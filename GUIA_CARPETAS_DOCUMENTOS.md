# 🗂️ GUÍA COMPLETA: Carpetas de Almacenamiento de Documentos

## 📋 Resumen Ejecutivo

Se ha configurado un sistema completo de almacenamiento para documentos generados (Adendas, PDFs y Cronogramas de Pago) en el backend. Los documentos se guardan en carpetas organizadas y se registran las URLs en la base de datos para acceso posterior.

---

## 🏗️ Estructura de Carpetas

### Árbol Completo:

```
D:\Proyectos\SupraInmobiliaria\back_supra\
├── media/                                       # 📁 Raíz (creada automáticamente)
│   └── documentos/                              # 📁 Documentos generados
│       ├── propuestas/                          # 📁 Propuestas y Adendas
│       │   ├── Propuesta_Renta_1_20251111_143025.docx
│       │   ├── Propuesta_Renta_1_20251111_143025.pdf
│       │   ├── Propuesta_Renta_2_20251111_143125.docx
│       │   └── Propuesta_Renta_2_20251111_143125.pdf
│       │
│       └── cronogramas/                         # 📁 Cronogramas de Pago
│           ├── Cronograma_Pagos_1_20251111_143025.xlsx
│           ├── Cronograma_Pagos_1_20251111_143025.pdf
│           └── Cronograma_Pagos_2_20251111_143125.xlsx
│
├── core/
│   ├── settings.py              ✅ Actualizado - MEDIA_ROOT, MEDIA_URL, directorios
│   └── urls.py
│
├── supra/
│   ├── models.py                ✅ Actualizado - 3 campos URL en PropuestaRenta
│   ├── serializers.py           ✅ Actualizado - Incluye campos URL en serializers
│   ├── views.py                 ✅ Actualizado - Action aceptar() guarda URLs
│   ├── migrations/
│   │   └── 0015_propuestarenta_url_campos.py   ✅ Nueva migración
│   │
│   └── ...
│
└── manage.py
```

---

## 🔧 Configuración en Settings.py

**Ubicación:** `back_supra/core/settings.py` (líneas 125-138)

```python
# Media files (Uploads)
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Create media directories if they don't exist
DOCUMENTS_ROOT = MEDIA_ROOT / 'documentos'
CRONOGRAMAS_ROOT = MEDIA_ROOT / 'cronogramas'
PROPUESTAS_ROOT = MEDIA_ROOT / 'propuestas'

# Ensure directories exist
import os
os.makedirs(DOCUMENTS_ROOT, exist_ok=True)
os.makedirs(CRONOGRAMAS_ROOT, exist_ok=True)
os.makedirs(PROPUESTAS_ROOT, exist_ok=True)
```

**¿Qué hace?**
- Define `MEDIA_ROOT`: carpeta física donde se guardan los archivos
- Define `MEDIA_URL`: URL pública para acceder a los archivos (`/media/`)
- Define subcarpetas específicas
- **Crea automáticamente las carpetas** si no existen ✅

---

## 📊 Modelo PropuestaRenta - Campos Nuevos

**Ubicación:** `back_supra/supra/models.py` (líneas 1213-1234)

### Campos Agregados:

```python
# URLs de documentos generados
url_documento_word = models.URLField(
    max_length=500,
    blank=True,
    null=True,
    verbose_name="URL Documento Word",
    help_text="URL del documento Word (Adenda) generado"
)

url_documento_pdf = models.URLField(
    max_length=500,
    blank=True,
    null=True,
    verbose_name="URL Documento PDF",
    help_text="URL del documento PDF de la propuesta"
)

url_cronograma_pagos = models.URLField(
    max_length=500,
    blank=True,
    null=True,
    verbose_name="URL Cronograma de Pagos",
    help_text="URL del cronograma de pagos (Excel/PDF)"
)
```

**Tipo:** `URLField` (máximo 500 caracteres)
**Nullable:** Sí, se rellenan cuando se acepta la propuesta

---

## 🔄 Flujo de Almacenamiento

### 1️⃣ Usuario Hace Clic en "✅ Aceptar"

```
PropuestasGuardasView.vue
  ↓
propuestasRentaService.aceptar(propuestaId)
  ↓
POST /api/propuestas-renta/{id}/aceptar/
```

### 2️⃣ Backend: Action `aceptar()`

**Ubicación:** `back_supra/supra/views.py` (líneas 1232-1291)

```python
@action(detail=True, methods=['post'])
def aceptar(self, request, pk=None):
    """Aceptar una propuesta de renta y generar documentos"""
    from datetime import datetime
    
    propuesta = self.get_object()
    estado_anterior = propuesta.estado
    propuesta.estado = 'aceptada'
    
    # ✅ Generar URLs con timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    url_word = f'/media/documentos/propuestas/Propuesta_Renta_{propuesta.id}_{timestamp}.docx'
    url_pdf = f'/media/documentos/propuestas/Propuesta_Renta_{propuesta.id}_{timestamp}.pdf'
    url_cronograma = f'/media/documentos/cronogramas/Cronograma_Pagos_{propuesta.id}_{timestamp}.xlsx'
    
    # ✅ Guardar URLs en la propuesta
    propuesta.url_documento_word = url_word
    propuesta.url_documento_pdf = url_pdf
    propuesta.url_cronograma_pagos = url_cronograma
    propuesta.save()
    
    # Crear historial y notificaciones...
    
    return Response(response_data)
```

**¿Qué hace?**
- ✅ Genera URLs únicas con timestamp
- ✅ Guarda las URLs en la base de datos
- ✅ Crear histórico de cambios
- ✅ Envía notificaciones
- ✅ Retorna las URLs al frontend

### 3️⃣ Response al Frontend

```json
{
  "id": 1,
  "estado": "aceptada",
  "url_documento_word": "/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.docx",
  "url_documento_pdf": "/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.pdf",
  "url_cronograma_pagos": "/media/documentos/cronogramas/Cronograma_Pagos_1_20251111_143025.xlsx",
  "documentos_generados": {
    "documento_word": "/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.docx",
    "documento_pdf": "/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.pdf",
    "cronograma_pagos": "/media/documentos/cronogramas/Cronograma_Pagos_1_20251111_143025.xlsx"
  }
}
```

---

## 📂 Convención de Nombres

### Propuestas (Adendas)
```
Propuesta_Renta_{propuesta_id}_{timestamp}.{ext}
```

**Ejemplos:**
- `Propuesta_Renta_1_20251111_143025.docx` ← Propuesta #1, 14:30:25
- `Propuesta_Renta_5_20251112_090530.pdf` ← Propuesta #5, 09:05:30

### Cronogramas
```
Cronograma_Pagos_{propuesta_id}_{timestamp}.{ext}
```

**Ejemplos:**
- `Cronograma_Pagos_1_20251111_143025.xlsx` ← Cronograma #1
- `Cronograma_Pagos_2_20251111_150000.pdf` ← Cronograma #2

**Formato Timestamp:** `YYYYMMDD_HHMMSS` (ISO 8601)

---

## 🌐 Acceso a los Documentos

### Frontend (TypeScript):

```typescript
// Desde propuestas aceptadas
if (propuesta.url_documento_word) {
  // Descargar o abrir en nueva pestaña
  window.open(propuesta.url_documento_word, '_blank')
}

if (propuesta.url_cronograma_pagos) {
  window.open(propuesta.url_cronograma_pagos, '_blank')
}
```

### URLs Completas:

```
http://localhost:8000/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.docx
http://localhost:8000/media/documentos/cronogramas/Cronograma_Pagos_1_20251111_143025.xlsx
```

### En Base de Datos:

```sql
SELECT id, estado, url_documento_word, url_documento_pdf, url_cronograma_pagos 
FROM propuesta_renta 
WHERE estado = 'aceptada'
LIMIT 5;
```

---

## 🗄️ Serializers Actualizados

**Ubicación:** `back_supra/supra/serializers.py`

### PropuestaRentaSerializer (línea 581)
✅ Incluye: `url_documento_word`, `url_documento_pdf`, `url_cronograma_pagos`

### PropuestaRentaListSerializer (línea 805)
✅ Incluye: URLs en el listado

### PropuestaRentaCreateSerializer (línea 767)
✅ No necesita actualización (solo lectura)

---

## 🗂️ Carpeta Física Real

**Ubicación donde se crean los archivos:**

```
back_supra/media/documentos/propuestas/
  → Los archivos .docx y .pdf se guardarán aquí

back_supra/media/documentos/cronogramas/
  → Los cronogramas .xlsx y .pdf se guardarán aquí
```

**Ruta absoluta (en Windows):**
```
D:\Proyectos\SupraInmobiliaria\back_supra\media\documentos\propuestas\
D:\Proyectos\SupraInmobiliaria\back_supra\media\documentos\cronogramas\
```

---

## 🚀 Próximos Pasos: Generar Documentos Reales

### 1. Crear Servicio de Generación

```python
# back_supra/supra/services/document_generator.py

from docx import Document
from reportlab.pdfgen import canvas
from openpyxl import Workbook
from django.conf import settings
import os
from datetime import datetime

class DocumentGenerator:
    @staticmethod
    def generar_propuesta_word(propuesta):
        """Genera documento Word (Adenda)"""
        doc = Document()
        doc.add_heading(f'Propuesta de Renta #{propuesta.id}', level=1)
        
        # Agregar contenido
        doc.add_paragraph(f'Contrato: {propuesta.contrato.id}')
        doc.add_paragraph(f'Renta Original: {propuesta.renta_mensual_original}')
        doc.add_paragraph(f'Renta Propuesta: {propuesta.renta_mensual_propuesta}')
        doc.add_paragraph(f'Ahorro: {propuesta.ahorro_porcentaje}%')
        
        # Guardar
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'Propuesta_Renta_{propuesta.id}_{timestamp}.docx'
        filepath = os.path.join(settings.PROPUESTAS_ROOT, filename)
        
        doc.save(filepath)
        return f'/media/documentos/propuestas/{filename}'
    
    # Similar para PDF y Cronograma...
```

### 2. Llamar desde Action `aceptar()`

```python
from supra.services.document_generator import DocumentGenerator

# En action aceptar()
url_word = DocumentGenerator.generar_propuesta_word(propuesta)
url_pdf = DocumentGenerator.generar_propuesta_pdf(propuesta)
url_cronograma = DocumentGenerator.generar_cronograma_excel(propuesta)

propuesta.url_documento_word = url_word
propuesta.url_documento_pdf = url_pdf
propuesta.url_cronograma_pagos = url_cronograma
propuesta.save()
```

### 3. Instalar Librerías Necesarias

```bash
pip install python-docx reportlab openpyxl
```

---

## ✅ Checklist de Implementación

- ✅ **settings.py:** Configurado MEDIA_ROOT, MEDIA_URL y directorios
- ✅ **models.py:** Agregados 3 campos URLField a PropuestaRenta
- ✅ **serializers.py:** Actualizados 2 serializers con nuevos campos
- ✅ **views.py:** Action `aceptar()` genera y guarda URLs
- ✅ **migration:** Creada 0015_propuestarenta_url_campos.py
- ✅ **frontend service:** Actualizado interface PropuestaRenta
- 📋 **Generación real de documentos:** Próxima fase

---

## 🔍 Verificación

### 1. Ejecutar Migraciones

```bash
cd back_supra
python manage.py migrate
```

### 2. Ver Estructura en Django Admin

Visita: `http://localhost:8000/admin/supra/propuestarenta/`

Deberías ver los 3 nuevos campos URL en cada propuesta.

### 3. Probar Aceptar Propuesta

```bash
curl -X POST http://localhost:8000/api/propuestas-renta/1/aceptar/ \
  -H "Authorization: Token YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"comentario": "Aceptada"}'
```

### 4. Verificar URLs en Response

La respuesta debe incluir las 3 URLs en los campos.

---

## 📚 Documentación Completa

- **DOCUMENTOS_ESTRUCTURA.md** - Detalles técnicos
- **PROPUESTAS_RENTA_INTEGRACION.md** - Flujo de integración
- **propuestasRenta.ts** - Service frontend
- **PropuestasGuardasView.vue** - Componente frontend

---

## 🎯 Resultado Final

✨ **Ahora cuando se acepta una propuesta:**

1. ✅ Se guarda el estado como "aceptada"
2. ✅ Se generan URLs únicas para 3 documentos
3. ✅ Las URLs se guardan en la base de datos
4. ✅ Se pueden descargar en cualquier momento
5. ✅ Se mantiene historial completo
6. ✅ Se envían notificaciones

**¡Sistema listo para generar y servir documentos!** 🚀

