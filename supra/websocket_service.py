import json
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .models import Ticket
from .serializers import TicketListSerializer


class WebSocketService:
    """Servicio para enviar notificaciones por WebSocket"""
    
    @staticmethod
    def send_tickets_update():
        """Enviar actualización de lista de tickets por WebSocket"""
        channel_layer = get_channel_layer()
        
        if channel_layer:
            # Obtener lista actualizada de tickets
            tickets = Ticket.objects.all().order_by('-created_at')
            serializer = TicketListSerializer(tickets, many=True)
            tickets_data = serializer.data
            first_ticket = tickets.first()
            
            # Enviar a todos los clientes conectados
            async_to_sync(channel_layer.group_send)(
                'tickets_updates',
                {
                    'type': 'ticket_update',
                    'message': {
                        'action': 'tickets_updated',
                        'tickets': tickets_data,
                        'timestamp': first_ticket.created_at.isoformat() if first_ticket else None
                    }
                }
            )
    
    @staticmethod
    def send_historial_notification(ticket_id, historial_data):
        """Enviar notificación específica de cambio de historial"""
        channel_layer = get_channel_layer()
        
        if channel_layer:
            async_to_sync(channel_layer.group_send)(
                'tickets_updates',
                {
                    'type': 'ticket_update',
                    'message': {
                        'action': 'historial_created',
                        'ticket_id': str(ticket_id),
                        'historial': historial_data,
                        'timestamp': historial_data.get('fecha_cambio')
                    }
                }
            )
