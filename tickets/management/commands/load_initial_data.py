from django.core.management.base import BaseCommand
from tickets.models import (
    Priority, TicketStatus, Channel, EventKind, ChatPlatform
)


class Command(BaseCommand):
    help = 'Cargar datos iniciales en las tablas de catálogos'

    def handle(self, *args, **options):
        self.stdout.write('Cargando datos iniciales...')
        
        # Crear prioridades
        priorities_data = [
            {'code': 'urgent', 'name': 'Urgente', 'order': 1, 'color': '#DC3545'},
            {'code': 'high', 'name': 'Alta', 'order': 2, 'color': '#FD7E14'},
            {'code': 'medium', 'name': 'Media', 'order': 3, 'color': '#FFC107'},
            {'code': 'low', 'name': 'Baja', 'order': 4, 'color': '#28A745'},
        ]
        
        for data in priorities_data:
            priority, created = Priority.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            if created:
                self.stdout.write(f'  ✓ Prioridad creada: {priority.name}')
        
        # Crear estados de tickets
        statuses_data = [
            {'code': 'new', 'name': 'Nuevo', 'description': 'Ticket recién creado', 'color': '#6C757D'},
            {'code': 'open', 'name': 'Abierto', 'description': 'Ticket abierto y en proceso', 'color': '#007BFF'},
            {'code': 'pending', 'name': 'Pendiente', 'description': 'Esperando información del solicitante', 'color': '#FFC107'},
            {'code': 'in_progress', 'name': 'En Proceso', 'description': 'Siendo atendido por un agente', 'color': '#17A2B8'},
            {'code': 'resolved', 'name': 'Resuelto', 'description': 'Problema resuelto', 'color': '#28A745'},
            {'code': 'closed', 'name': 'Cerrado', 'description': 'Ticket cerrado', 'color': '#6C757D', 'is_final': True},
            {'code': 'canceled', 'name': 'Cancelado', 'description': 'Ticket cancelado', 'color': '#DC3545', 'is_final': True},
        ]
        
        for data in statuses_data:
            status, created = TicketStatus.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            if created:
                self.stdout.write(f'  ✓ Estado creado: {status.name}')
        
        # Crear canales
        channels_data = [
            {'code': 'portal', 'name': 'Portal RR.HH.', 'description': 'Portal web de recursos humanos'},
            {'code': 'email', 'name': 'Email', 'description': 'Correo electrónico'},
            {'code': 'whatsapp', 'name': 'WhatsApp', 'description': 'WhatsApp con chatbot'},
            {'code': 'bot', 'name': 'Chatbot Web', 'description': 'Chatbot en sitio web'},
            {'code': 'phone', 'name': 'Teléfono', 'description': 'Llamada telefónica'},
            {'code': 'manual', 'name': 'Manual', 'description': 'Registro manual por agente'},
        ]
        
        for data in channels_data:
            channel, created = Channel.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            if created:
                self.stdout.write(f'  ✓ Canal creado: {channel.name}')
        
        # Crear tipos de eventos
        event_kinds_data = [
            {'code': 'created', 'name': 'Creación', 'description': 'Ticket creado', 'icon': 'plus', 'color': '#28A745'},
            {'code': 'updated', 'name': 'Actualización', 'description': 'Información actualizada', 'icon': 'edit', 'color': '#007BFF'},
            {'code': 'assigned', 'name': 'Asignación', 'description': 'Ticket asignado a agente', 'icon': 'user', 'color': '#6F42C1'},
            {'code': 'status_changed', 'name': 'Cambio de Estado', 'description': 'Estado del ticket cambiado', 'icon': 'arrow-right', 'color': '#FD7E14'},
            {'code': 'comment', 'name': 'Comentario', 'description': 'Comentario agregado', 'icon': 'message', 'color': '#17A2B8'},
            {'code': 'attachment', 'name': 'Adjunto', 'description': 'Archivo adjunto', 'icon': 'paperclip', 'color': '#20C997'},
            {'code': 'bot', 'name': 'Acción de Bot', 'description': 'Acción realizada por bot', 'icon': 'robot', 'color': '#6C757D'},
        ]
        
        for data in event_kinds_data:
            event_kind, created = EventKind.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            if created:
                self.stdout.write(f'  ✓ Tipo de evento creado: {event_kind.name}')
        
        # Crear plataformas de chat
        chat_platforms_data = [
            {'code': 'whatsapp', 'name': 'WhatsApp', 'description': 'WhatsApp Business API'},
            {'code': 'webbot', 'name': 'Bot Web', 'description': 'Chatbot en sitio web'},
            {'code': 'other', 'name': 'Otro', 'description': 'Otras plataformas de chat'},
        ]
        
        for data in chat_platforms_data:
            platform, created = ChatPlatform.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            if created:
                self.stdout.write(f'  ✓ Plataforma de chat creada: {platform.name}')
        
        self.stdout.write(
            self.style.SUCCESS('✓ Datos iniciales cargados exitosamente!')
        )
