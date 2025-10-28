import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from django.db.models import Q
from rest_framework.authtoken.models import Token
from .models import Ticket, Perfil
from .serializers import TicketListSerializer

User = get_user_model()


class TicketConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        print("🔌 Intentando conectar WebSocket...")
        
        # Obtener el token de autenticación desde los query parameters
        query_string = self.scope['query_string'].decode()
        print(f"📝 Query string: {query_string}")
        
        token_key = None
        if 'token=' in query_string:
            token_key = query_string.split('token=')[1].split('&')[0]
        
        print(f"🔑 Token encontrado: {token_key[:10] if token_key else 'None'}...")
        
        if not token_key:
            print("❌ No se encontró token, cerrando conexión")
            await self.close()
            return
        
        # Verificar el token
        user = await self.get_user_from_token(token_key)
        if not user:
            print("❌ Token inválido, cerrando conexión")
            await self.close()
            return
        
        print(f"✅ Usuario autenticado: {user.email}")
        self.user = user
        self.room_group_name = 'tickets_updates'
        
        # Unirse al grupo de tickets
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        print("✅ WebSocket conectado exitosamente")
        
        # Enviar lista inicial de tickets
        await self.send_tickets_list()

    async def disconnect(self, close_code):
        print(f"❌ WebSocket desconectado. Código: {close_code}")
        # Salir del grupo cuando se desconecta
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )

    async def receive(self, text_data):
        print(f"📨 Mensaje recibido: {text_data}")
        try:
            text_data_json = json.loads(text_data)
            message = text_data_json.get('message', '')
            
            # Reenviar mensaje al grupo
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'ticket_update',
                    'message': message
                }
            )
        except json.JSONDecodeError:
            print("❌ Error decodificando JSON")

    async def ticket_update(self, event):
        print(f"🔄 Enviando actualización: {event}")
        # Enviar actualización a todos los clientes conectados
        await self.send(text_data=json.dumps({
            'type': 'ticket_update',
            'message': event['message']
        }))

    async def send_tickets_list(self):
        """Enviar la lista actual de tickets"""
        print("📋 Obteniendo lista de tickets...")
        try:
            tickets = await self.get_tickets()
            print(f"📊 Enviando {len(tickets)} tickets")
            await self.send(text_data=json.dumps({
                'type': 'tickets_list',
                'tickets': tickets
            }))
        except Exception as e:
            print(f"❌ Error obteniendo tickets: {e}")

    @database_sync_to_async
    def get_user_from_token(self, token_key):
        """Obtener usuario desde el token"""
        try:
            token = Token.objects.get(key=token_key)
            return token.user
        except Token.DoesNotExist:
            return None

    @database_sync_to_async
    def get_tickets(self):
        """Obtener lista de tickets según el perfil del usuario"""
        user = self.user
        perfiles = user.get_perfiles()  # Obtener perfiles del usuario
        perfil_nombres = [p.nombre.lower() for p in perfiles]
        
        print(f"👤 Usuario: {user.nombre}, Perfiles: {perfil_nombres}")
        
        # Si es admin, mostrar todos los tickets
        if any(nombre in ['admin', 'administrador'] for nombre in perfil_nombres):
            print("👑 Usuario es Admin - enviando todos los tickets")
            tickets = Ticket.objects.all().order_by('-created_at')
        
        # Si es agente, mostrar solo tickets asignados
        elif any(nombre in ['agente', 'agent', 'support', 'soporte'] for nombre in perfil_nombres):
            print("🎫 Usuario es Agente - enviando solo tickets asignados")
            try:
                agent = user.agent
                tickets = Ticket.objects.filter(agent=agent).order_by('-created_at')
            except:
                print("⚠️ Usuario es agente pero no tiene Agent asociado")
                tickets = Ticket.objects.none()
        
        # Si es cliente o solicitante, mostrar solo tickets que ha solicitado
        else:
            print("👥 Usuario es Cliente/Solicitante - enviando solo tickets solicitados")
            tickets = Ticket.objects.filter(requester=user).order_by('-created_at')
        
        serializer = TicketListSerializer(tickets, many=True)
        return serializer.data
