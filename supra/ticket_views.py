from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Q
from .models import (
    Priority, TicketStatus, Channel, Team, Agent, Category, SLAPolicy,
    Ticket, TicketParticipant, EventKind, TicketEvent, TicketComment,
    TicketAttachment, SatisfactionSurvey, ChatPlatform, ChatSession,
    ChatMessage, TicketSourceLink, HistorialTicketStatus
)
from .serializers import (
    PrioritySerializer, TicketStatusSerializer, ChannelSerializer, EventKindSerializer, ChatPlatformSerializer,
    TeamSerializer, TeamListSerializer, AgentSerializer, AgentListSerializer,
    CategorySerializer, CategoryListSerializer, SLAPolicySerializer,
    TicketSerializer, TicketListSerializer, TicketCreateSerializer,
    TicketParticipantSerializer, TicketEventSerializer, TicketCommentSerializer,
    TicketAttachmentSerializer, SatisfactionSurveySerializer,
    ChatSessionSerializer, ChatMessageSerializer, TicketSourceLinkSerializer,
    HistorialTicketStatusSerializer
)


# ==================== VIEWSETS PARA CATÁLOGOS ====================

class PriorityViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Priority"""
    queryset = Priority.objects.all()
    serializer_class = PrioritySerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def activos(self, request):
        """Obtener prioridades activas"""
        priorities = Priority.objects.filter(is_active=True).order_by('order')
        serializer = PrioritySerializer(priorities, many=True)
        return Response(serializer.data)


class TicketStatusViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo TicketStatus"""
    queryset = TicketStatus.objects.all()
    serializer_class = TicketStatusSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def activos(self, request):
        """Obtener estados activos"""
        statuses = TicketStatus.objects.filter(is_active=True)
        serializer = TicketStatusSerializer(statuses, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def finales(self, request):
        """Obtener estados finales"""
        final_statuses = TicketStatus.objects.filter(is_final=True, is_active=True)
        serializer = TicketStatusSerializer(final_statuses, many=True)
        return Response(serializer.data)


class ChannelViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Channel"""
    queryset = Channel.objects.all()
    serializer_class = ChannelSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def activos(self, request):
        """Obtener canales activos"""
        channels = Channel.objects.filter(is_active=True)
        serializer = ChannelSerializer(channels, many=True)
        return Response(serializer.data)


class EventKindViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo EventKind"""
    queryset = EventKind.objects.all()
    serializer_class = EventKindSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def activos(self, request):
        """Obtener tipos de eventos activos"""
        event_kinds = EventKind.objects.filter(is_active=True)
        serializer = EventKindSerializer(event_kinds, many=True)
        return Response(serializer.data)


class ChatPlatformViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo ChatPlatform"""
    queryset = ChatPlatform.objects.all()
    serializer_class = ChatPlatformSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def activos(self, request):
        """Obtener plataformas activas"""
        platforms = ChatPlatform.objects.filter(is_active=True)
        serializer = ChatPlatformSerializer(platforms, many=True)
        return Response(serializer.data)


# ==================== VIEWSETS PARA EQUIPOS Y AGENTES ====================

class TeamViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Team"""
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return TeamListSerializer
        return TeamSerializer
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar equipos por nombre"""
        query = request.query_params.get('q', '')
        if query:
            teams = Team.objects.filter(name__icontains=query)
        else:
            teams = Team.objects.all()
        serializer = TeamListSerializer(teams, many=True)
        return Response(serializer.data)


class AgentViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Agent"""
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return AgentListSerializer
        return AgentSerializer
    
    @action(detail=False, methods=['get'])
    def activos(self, request):
        """Obtener agentes activos"""
        agents = Agent.objects.filter(active=True)
        serializer = AgentListSerializer(agents, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def por_equipo(self, request):
        """Obtener agentes por equipo"""
        team_id = request.query_params.get('team_id')
        if team_id:
            agents = Agent.objects.filter(teams__id=team_id, active=True)
            serializer = AgentListSerializer(agents, many=True)
            return Response(serializer.data)
        return Response({'error': 'team_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


# ==================== VIEWSETS PARA CATEGORÍAS ====================

class CategoryViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Category"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return CategoryListSerializer
        return CategorySerializer
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar categorías por nombre"""
        query = request.query_params.get('q', '')
        if query:
            categories = Category.objects.filter(name__icontains=query)
        else:
            categories = Category.objects.all()
        serializer = CategoryListSerializer(categories, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def padres(self, request):
        """Obtener categorías padre (sin parent)"""
        parent_categories = Category.objects.filter(parent__isnull=True)
        serializer = CategoryListSerializer(parent_categories, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def hijos(self, request, pk=None):
        """Obtener categorías hijas de una categoría"""
        category = self.get_object()
        children = Category.objects.filter(parent=category)
        serializer = CategoryListSerializer(children, many=True)
        return Response(serializer.data)


class SLAPolicyViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo SLAPolicy"""
    queryset = SLAPolicy.objects.all()
    serializer_class = SLAPolicySerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def activas(self, request):
        """Obtener políticas SLA activas"""
        policies = SLAPolicy.objects.filter(active=True)
        serializer = SLAPolicySerializer(policies, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def por_equipo(self, request):
        """Obtener políticas SLA por equipo"""
        team_id = request.query_params.get('team_id')
        if team_id:
            policies = SLAPolicy.objects.filter(team_id=team_id, active=True)
            serializer = SLAPolicySerializer(policies, many=True)
            return Response(serializer.data)
        return Response({'error': 'team_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


# ==================== VIEWSETS PARA TICKETS ====================

class TicketViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Ticket"""
    queryset = Ticket.objects.all()
    serializer_class = TicketSerializer
    
    def get_serializer_class(self):
        if self.action == 'list':
            return TicketListSerializer
        elif self.action == 'create':
            return TicketCreateSerializer
        return TicketSerializer
    
    def get_permissions(self):
        """Permisos dinámicos según la acción"""
        if self.action == 'create':
            permission_classes = [AllowAny]  # público
        else:
            permission_classes = [IsAuthenticated]  # requiere token
        return [permission() for permission in permission_classes]

    def get_queryset(self):
        """Filtrar tickets según parámetros de consulta"""
        queryset = Ticket.objects.all()
        # Búsqueda global en múltiples campos
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(number__icontains=search) |
                Q(title__icontains=search) |
                Q(description__icontains=search) |
                Q(requester__nombre__icontains=search) |
                Q(requester__email__icontains=search) |
                Q(cliente__nombre__icontains=search) |
                Q(cliente__email__icontains=search) |
                Q(agent__user__nombre__icontains=search) |
                Q(agent__user__email__icontains=search) |
                Q(team__name__icontains=search) |
                Q(category__name__icontains=search) |
                Q(sub_consulta__nombre__icontains=search) |
                Q(sub_consulta__consulta__nombre__icontains=search) |
                Q(priority__name__icontains=search) |
                Q(status__name__icontains=search) |
                Q(channel__name__icontains=search) |
                Q(tags__icontains=search)  # Para búsqueda en tags JSON
            )

        # Filtro por nombre de estado
        status_name = self.request.query_params.get('status_name')
        if status_name:
            queryset = queryset.filter(status__name__icontains=status_name)
        # Filtro por nombre de estado
        channel_name = self.request.query_params.get('channel_name')
        if channel_name:
            queryset = queryset.filter(channel__name__icontains=channel_name)
        
        # Filtro por agent_id o user_id
        agent_id = self.request.query_params.get('agent_id')
        user_id = self.request.query_params.get('user_id')
        
        if agent_id:
            queryset = queryset.filter(agent_id=agent_id)
        elif user_id:
            # Si se envía user_id, buscar el Agent asociado a ese usuario
            queryset = queryset.filter(agent__user_id=user_id)

        return queryset
    
    @action(detail=False, methods=['get'])
    def mis_tickets(self, request):
        """Obtener tickets del usuario autenticado"""
        user_tickets = Ticket.objects.filter(requester=request.user)
        serializer = TicketListSerializer(user_tickets, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def asignados(self, request):
        """Obtener tickets asignados al usuario autenticado"""
        try:
            agent = request.user.agent
            assigned_tickets = Ticket.objects.filter(agent=agent)
            serializer = TicketListSerializer(assigned_tickets, many=True)
            return Response(serializer.data)
        except:
            return Response({'error': 'Usuario no es un agente'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def por_estado(self, request):
        """Obtener tickets por estado"""
        status_id = request.query_params.get('status_id')
        if status_id:
            tickets = Ticket.objects.filter(status_id=status_id)
            serializer = TicketListSerializer(tickets, many=True)
            return Response(serializer.data)
        return Response({'error': 'status_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def por_prioridad(self, request):
        """Obtener tickets por prioridad"""
        priority_id = request.query_params.get('priority_id')
        if priority_id:
            tickets = Ticket.objects.filter(priority_id=priority_id)
            serializer = TicketListSerializer(tickets, many=True)
            return Response(serializer.data)
        return Response({'error': 'priority_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def sla_vencidos(self, request):
        """Obtener tickets con SLA vencido"""
        overdue_tickets = Ticket.objects.filter(
            Q(is_sla_response_breached=True) | Q(is_sla_resolve_breached=True)
        )
        serializer = TicketListSerializer(overdue_tickets, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def asignar(self, request, pk=None):
        """Asignar ticket a un agente"""
        ticket = self.get_object()
        agent_id = request.data.get('agent_id')
        
        if not agent_id:
            return Response(
                {'error': 'agent_id es requerido'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            agent = Agent.objects.get(id=agent_id)
            ticket.agent = agent
            ticket.save()
            return Response({'message': 'Ticket asignado correctamente'})
        except Agent.DoesNotExist:
            return Response(
                {'error': 'Agente no encontrado'}, 
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=True, methods=['post'])
    def cambiar_estado(self, request, pk=None):
        """Cambiar estado de un ticket"""
        ticket = self.get_object()
        status_id = request.data.get('status_id')
        
        if not status_id:
            return Response(
                {'error': 'status_id es requerido'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            new_status = TicketStatus.objects.get(id=status_id)
            old_status = ticket.status
            ticket.status = new_status
            ticket.save()
            
            # Crear evento de cambio de estado
            TicketEvent.objects.create(
                ticket=ticket,
                actor=request.user,
                kind=EventKind.objects.get(code='status_changed'),
                from_value={'status': old_status.name if old_status else None},
                to_value={'status': new_status.name},
                note=f'Estado cambiado de {old_status.name if old_status else "N/A"} a {new_status.name}'
            )
            
            return Response({'message': 'Estado cambiado correctamente'})
        except TicketStatus.DoesNotExist:
            return Response(
                {'error': 'Estado no encontrado'}, 
                status=status.HTTP_404_NOT_FOUND
            )


# ==================== VIEWSETS PARA PARTICIPANTES Y EVENTOS ====================

class TicketParticipantViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo TicketParticipant"""
    queryset = TicketParticipant.objects.all()
    serializer_class = TicketParticipantSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def por_ticket(self, request):
        """Obtener participantes de un ticket"""
        ticket_id = request.query_params.get('ticket_id')
        if ticket_id:
            participants = TicketParticipant.objects.filter(ticket_id=ticket_id)
            serializer = TicketParticipantSerializer(participants, many=True)
            return Response(serializer.data)
        return Response({'error': 'ticket_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class TicketEventViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo TicketEvent"""
    queryset = TicketEvent.objects.all()
    serializer_class = TicketEventSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def por_ticket(self, request):
        """Obtener eventos de un ticket"""
        ticket_id = request.query_params.get('ticket_id')
        if ticket_id:
            events = TicketEvent.objects.filter(ticket_id=ticket_id).order_by('-created_at')
            serializer = TicketEventSerializer(events, many=True)
            return Response(serializer.data)
        return Response({'error': 'ticket_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class TicketCommentViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo TicketComment"""
    queryset = TicketComment.objects.all()
    serializer_class = TicketCommentSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def por_ticket(self, request):
        """Obtener comentarios de un ticket"""
        ticket_id = request.query_params.get('ticket_id')
        if ticket_id:
            comments = TicketComment.objects.filter(ticket_id=ticket_id).order_by('-created_at')
            serializer = TicketCommentSerializer(comments, many=True)
            return Response(serializer.data)
        return Response({'error': 'ticket_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class TicketAttachmentViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo TicketAttachment"""
    queryset = TicketAttachment.objects.all()
    serializer_class = TicketAttachmentSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def por_ticket(self, request):
        """Obtener adjuntos de un ticket"""
        ticket_id = request.query_params.get('ticket_id')
        if ticket_id:
            attachments = TicketAttachment.objects.filter(ticket_id=ticket_id)
            serializer = TicketAttachmentSerializer(attachments, many=True)
            return Response(serializer.data)
        return Response({'error': 'ticket_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class SatisfactionSurveyViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo SatisfactionSurvey"""
    queryset = SatisfactionSurvey.objects.all()
    serializer_class = SatisfactionSurveySerializer
    permission_classes = [IsAuthenticated]


# ==================== VIEWSETS PARA CHAT ====================

class ChatSessionViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo ChatSession"""
    queryset = ChatSession.objects.all()
    serializer_class = ChatSessionSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def activas(self, request):
        """Obtener sesiones activas"""
        active_sessions = ChatSession.objects.filter(is_active=True)
        serializer = ChatSessionSerializer(active_sessions, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def por_telefono(self, request):
        """Obtener sesión por teléfono"""
        phone = request.query_params.get('phone')
        if phone:
            sessions = ChatSession.objects.filter(phone_e164=phone)
            serializer = ChatSessionSerializer(sessions, many=True)
            return Response(serializer.data)
        return Response({'error': 'phone es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class ChatMessageViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo ChatMessage"""
    queryset = ChatMessage.objects.all()
    serializer_class = ChatMessageSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def por_sesion(self, request):
        """Obtener mensajes de una sesión"""
        session_id = request.query_params.get('session_id')
        if session_id:
            messages = ChatMessage.objects.filter(session_id=session_id).order_by('created_at')
            serializer = ChatMessageSerializer(messages, many=True)
            return Response(serializer.data)
        return Response({'error': 'session_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class TicketSourceLinkViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo TicketSourceLink"""
    queryset = TicketSourceLink.objects.all()
    serializer_class = TicketSourceLinkSerializer
    permission_classes = [IsAuthenticated]


class HistorialTicketStatusViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo HistorialTicketStatus"""
    queryset = HistorialTicketStatus.objects.all()
    serializer_class = HistorialTicketStatusSerializer
    permission_classes = [AllowAny]
    
    @action(detail=False, methods=['get'])
    def por_ticket(self, request):
        """Obtener historial de cambios de estado de un ticket"""
        ticket_id = request.query_params.get('ticket_id')
        if ticket_id:
            historial = HistorialTicketStatus.objects.filter(ticket_id=ticket_id).order_by('-fecha_cambio')
            serializer = HistorialTicketStatusSerializer(historial, many=True)
            return Response(serializer.data)
        return Response({'error': 'ticket_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
