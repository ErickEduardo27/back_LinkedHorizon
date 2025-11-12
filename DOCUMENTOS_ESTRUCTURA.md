# 📁 Estructura de Carpetas para Documentos Generados

## Configuración General

Los documentos se guardan en la carpeta `media/` en la raíz del proyecto backend:

```
back_supra/
├── media/                                    # Carpeta raíz de media
│   ├── documentos/                          # Documentos generados
│   │   ├── propuestas/                      # Propuestas Word y PDF
│   │   │   ├── Propuesta_Renta_1_20251111_143025.docx
│   │   │   ├── Propuesta_Renta_1_20251111_143025.pdf
│   │   │   ├── Propuesta_Renta_2_20251111_143125.docx
│   │   │   └── Propuesta_Renta_2_20251111_143125.pdf
│   │   │
│   │   └── cronogramas/                     # Cronogramas de pago
│   │       ├── Cronograma_Pagos_1_20251111_143025.xlsx
│   │       ├── Cronograma_Pagos_1_20251111_143025.pdf
│   │       └── Cronograma_Pagos_2_20251111_143125.xlsx
│   │
├── core/
│   ├── settings.py                          # Configuración con MEDIA_ROOT y MEDIA_URL
│   └── urls.py
├── supra/
│   ├── models.py                            # Modelo PropuestaRenta con campos URL
│   ├── serializers.py
│   └── views.py                             # ViewSet con action aceptar()
│
└── manage.py
```

## Configuración en Settings

En `core/settings.py` está configurado:

```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Subdirectorios específicos
DOCUMENTS_ROOT = MEDIA_ROOT / 'documentos'
CRONOGRAMAS_ROOT = MEDIA_ROOT / 'cronogramas'
PROPUESTAS_ROOT = MEDIA_ROOT / 'propuestas'

# Los directorios se crean automáticamente si no existen
import os
os.makedirs(DOCUMENTS_ROOT, exist_ok=True)
os.makedirs(CRONOGRAMAS_ROOT, exist_ok=True)
os.makedirs(PROPUESTAS_ROOT, exist_ok=True)
```

## Campos URL en Modelo

El modelo `PropuestaRenta` tiene 3 nuevos campos URLField:

```python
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

## Naming Convention (Convención de Nombres)

### Para Propuestas (Word y PDF):
```
Propuesta_Renta_{propuesta_id}_{timestamp}.{ext}
```

**Ejemplo:**
- `Propuesta_Renta_1_20251111_143025.docx`
- `Propuesta_Renta_2_20251111_150530.pdf`

### Para Cronogramas:
```
Cronograma_Pagos_{propuesta_id}_{timestamp}.{ext}
```

**Ejemplo:**
- `Cronograma_Pagos_1_20251111_143025.xlsx`
- `Cronograma_Pagos_5_20251111_151045.pdf`

**Timestamp Format:** `YYYYMMDD_HHMMSS`

## URLs en Base de Datos

Las URLs se guardan en la base de datos de la siguiente forma:

```
/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.docx
/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.pdf
/media/documentos/cronogramas/Cronograma_Pagos_1_20251111_143025.xlsx
```

## API Response Ejemplo

Cuando se acepta una propuesta, la respuesta es:

```json
{
  "id": 1,
  "contrato": 1,
  "renta_mensual_original": 3500.00,
  "renta_mensual_propuesta": 2980.00,
  "estado": "aceptada",
  "url_documento_word": "/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.docx",
  "url_documento_pdf": "/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.pdf",
  "url_cronograma_pagos": "/media/documentos/cronogramas/Cronograma_Pagos_1_20251111_143025.xlsx",
  "creado_en": "2025-11-11T14:30:25.123456Z",
  "documentos_generados": {
    "documento_word": "/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.docx",
    "documento_pdf": "/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.pdf",
    "cronograma_pagos": "/media/documentos/cronogramas/Cronograma_Pagos_1_20251111_143025.xlsx",
    "mensaje": "Propuesta aceptada. Documentos generados exitosamente"
  }
}
```

## URLs en Django Admin

En `admin.py`, puedes ver los campos:

```python
class PropuestaRentaAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'contrato', 'renta_mensual_propuesta', 'estado',
        'url_documento_word', 'url_documento_pdf', 'url_cronograma_pagos'
    ]
    readonly_fields = [
        'creado_en', 'actualizado_en',
        'url_documento_word', 'url_documento_pdf', 'url_cronograma_pagos'
    ]
```

## Acceso a los Documentos

### Desde el Frontend (descarga):

```typescript
// Descargar documento Word
window.open('/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.docx', '_blank')

// Descargar documento PDF
window.open('/media/documentos/propuestas/Propuesta_Renta_1_20251111_143025.pdf', '_blank')

// Descargar cronograma
window.open('/media/documentos/cronogramas/Cronograma_Pagos_1_20251111_143025.xlsx', '_blank')
```

### Desde el Backend (lectura):

```python
from django.conf import settings
import os

word_path = os.path.join(settings.PROPUESTAS_ROOT, 'Propuesta_Renta_1_20251111_143025.docx')
if os.path.exists(word_path):
    with open(word_path, 'rb') as f:
        documento = f.read()
```

## URLs de Django (urls.py)

Para servir archivos media en desarrollo, asegúrate de tener en `core/urls.py`:

```python
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # ... tus URLs ...
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

**Nota:** En producción, usa un servidor web (Nginx, Apache) o CDN para servir archivos media.

## Generación de Documentos (Implementación Futura)

### Estructura recomendada:

```
supra/
├── services/
│   ├── __init__.py
│   ├── document_generator.py      # Genera Word y PDF
│   ├── cronograma_generator.py    # Genera cronogramas Excel
│   └── file_manager.py            # Maneja almacenamiento
│
└── tasks/                          # Celery tasks (asincrónico)
    ├── __init__.py
    └── generate_documents_task.py
```

### Ejemplo básico (documento_generator.py):

```python
from django.conf import settings
from datetime import datetime
import os

class DocumentoGenerator:
    @staticmethod
    def generar_propuesta_word(propuesta_id, propuesta_data):
        """Genera documento Word"""
        from docx import Document
        
        doc = Document()
        doc.add_heading('Propuesta de Renta', level=1)
        # ... agregar contenido ...
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'Propuesta_Renta_{propuesta_id}_{timestamp}.docx'
        filepath = os.path.join(settings.PROPUESTAS_ROOT, filename)
        
        doc.save(filepath)
        return filepath

    @staticmethod
    def generar_cronograma_excel(propuesta_id, cronograma_data):
        """Genera cronograma en Excel"""
        from openpyxl import Workbook
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Cronograma"
        # ... agregar datos ...
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'Cronograma_Pagos_{propuesta_id}_{timestamp}.xlsx'
        filepath = os.path.join(settings.CRONOGRAMAS_ROOT, filename)
        
        wb.save(filepath)
        return filepath
```

## Permisos de Carpeta

Asegúrate que la carpeta `media/` tiene permisos de lectura/escritura:

```bash
# Linux/Mac
chmod 755 media/
chmod 755 media/documentos/
chmod 755 media/documentos/propuestas/
chmod 755 media/documentos/cronogramas/

# Windows (NTFS) - Automatizado en settings.py
```

## Limpieza de Documentos Antiguos

Implementar job periódico:

```python
from datetime import datetime, timedelta
import os

def limpiar_documentos_antiguos(dias=30):
    """Elimina documentos más antiguos que N días"""
    from django.conf import settings
    
    fecha_limite = datetime.now() - timedelta(days=dias)
    timestamp_limite = fecha_limite.strftime('%Y%m%d')
    
    for root, dirs, files in os.walk(settings.DOCUMENTS_ROOT):
        for file in files:
            filepath = os.path.join(root, file)
            if os.path.getmtime(filepath) < fecha_limite.timestamp():
                os.remove(filepath)
                print(f"Eliminado: {filepath}")
```

## Migración a Ejecutar

```bash
cd back_supra
python manage.py migrate
```

Migración: `0015_propuestarenta_url_campos.py`

## Verificación

```bash
# Ver estructura de carpetas creadas
ls -la back_supra/media/

# Ver propuestas almacenadas
ls -la back_supra/media/documentos/propuestas/

# Ver cronogramas
ls -la back_supra/media/documentos/cronogramas/
```

