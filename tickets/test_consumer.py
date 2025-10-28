import json
from channels.generic.websocket import AsyncWebsocketConsumer


class TestConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        print("🔌 TestConsumer: Intentando conectar...")
        await self.accept()
        print("✅ TestConsumer: Conectado exitosamente")
        await self.send(text_data=json.dumps({
            'type': 'connection',
            'message': 'WebSocket conectado correctamente'
        }))

    async def disconnect(self, close_code):
        print(f"❌ TestConsumer: Desconectado. Código: {close_code}")

    async def receive(self, text_data):
        print(f"📨 TestConsumer: Mensaje recibido: {text_data}")
        await self.send(text_data=json.dumps({
            'type': 'echo',
            'message': f'Echo: {text_data}'
        }))
