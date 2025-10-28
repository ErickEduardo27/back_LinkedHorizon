# Configuración de WebSockets con Redis

## 🚀 Instalación y Configuración

### 1. Instalar Redis

#### Opción A: Usando el script automático (Windows)
```bash
# Ejecutar el script de instalación
install_redis_windows.bat
```

#### Opción B: Instalación manual
1. Descargar Redis para Windows desde: https://github.com/microsoftarchive/redis/releases
2. Extraer y ejecutar `redis-server.exe`

### 2. Instalar dependencias de Python
```bash
pip install -r requirements.txt
```

### 3. Ejecutar el servidor Django
```bash
# En lugar de uvicorn, usar:
python manage.py runserver 0.0.0.0:8000

# O si prefieres seguir usando uvicorn:
uvicorn core.asgi:application --reload --host 0.0.0.0 --port 8000
```

## 🔌 Conexión WebSocket

### URL de conexión:
```
ws://localhost:8000/ws/tickets/?token=TU_TOKEN_AQUI
```

### Ejemplo de conexión JavaScript:
```javascript
const token = 'tu_token_de_autenticacion';
const ws = new WebSocket(`ws://localhost:8000/ws/tickets/?token=${token}`);

ws.onopen = function(event) {
    console.log('✅ Conectado al WebSocket');
};

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('📨 Mensaje recibido:', data);
    
    if (data.type === 'tickets_list') {
        console.log('📋 Lista de tickets:', data.tickets);
    } else if (data.type === 'ticket_update') {
        console.log('🔄 Actualización:', data.message);
    }
};

ws.onclose = function(event) {
    console.log('❌ Conexión cerrada');
};
```

## 📡 Eventos WebSocket

### 1. `tickets_list`
Se envía cuando se conecta un cliente:
```json
{
    "type": "tickets_list",
    "tickets": [...]
}
```

### 2. `ticket_update`
Se envía cuando se crea un nuevo historial:
```json
{
    "type": "ticket_update",
    "message": {
        "action": "historial_created",
        "ticket_id": "uuid-del-ticket",
        "historial": {...},
        "timestamp": "2025-01-20T10:30:00Z"
    }
}
```

## 🧪 Pruebas

### 1. Probar WebSocket con Python:
```bash
python test_websocket.py
```

### 2. Crear un nuevo historial para probar:
```python
from tickets.models import HistorialTicketStatus, Ticket, TicketStatus

# Obtener un ticket y estado existente
ticket = Ticket.objects.first()
status = TicketStatus.objects.first()

# Crear nuevo historial (esto debería enviar notificación por WebSocket)
historial = HistorialTicketStatus.objects.create(
    ticket=ticket,
    estado=status,
    descripcion="Prueba de WebSocket",
    justificacion="Test automático"
)
```

## 🔧 Configuración Avanzada

### Variables de entorno (.env):
```env
REDIS_URL=redis://127.0.0.1:6379/1
CHANNEL_LAYERS_BACKEND=channels_redis.core.RedisChannelLayer
```

### Configuración de Redis en settings.py:
```python
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {
            "hosts": [('127.0.0.1', 6379)],
        },
    },
}
```

## 🐛 Solución de Problemas

### Error: "Redis connection failed"
- Verificar que Redis esté ejecutándose: `redis-cli ping`
- Debería responder: `PONG`

### Error: "WebSocket connection failed"
- Verificar que el token sea válido
- Verificar que el servidor esté ejecutándose en el puerto correcto

### Error: "ModuleNotFoundError: No module named 'channels'"
```bash
pip install channels channels-redis redis
```

## 📝 Notas Importantes

1. **Redis debe estar ejecutándose** antes de iniciar el servidor Django
2. **El token de autenticación** es requerido para conectarse al WebSocket
3. **Las notificaciones se envían automáticamente** cuando se crea un nuevo `HistorialTicketStatus`
4. **Todos los clientes conectados** reciben las actualizaciones en tiempo real
