from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import (
    Usuario, TipoCliente, Cliente, Consulta, SubConsulta, Componente, Perfil, PerfilComponente, PerfilUsuario,
    Priority, TicketStatus, Channel, Team, Agent, Category, SLAPolicy,
    Ticket, TicketParticipant, EventKind, TicketEvent, TicketComment,
    TicketAttachment, SatisfactionSurvey, ChatPlatform, ChatSession,
    ChatMessage, TicketSourceLink, HistorialTicketStatus, Ubigeo, Local, Contrato, DocumentoContrato, PropuestaRenta,
    HistorialPropuesta, TagPropuesta, PropuestaTag, NotificacionPropuesta, bonificacion, Agencia
)


class UsuarioCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear usuarios con validación de password"""
    password = serializers.CharField(write_only=True)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = Usuario
        fields = ['id', 'username', 'nombre', 'email', 'password', 'password_confirm', 'estado']
        read_only_fields = ['id']  
        
    def validate(self, attrs):
        """Validar que las contraseñas coincidan"""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Las contraseñas no coinciden")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        password = validated_data.pop('password')

        # ✅ Crear usuario en memoria (no en DB todavía)
        user = Usuario(**validated_data)
        user.set_password(password)  # Esto aplica el hash
        user.save()                  # Aquí recién se guarda

        return user


class UsuarioSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Usuario (sin password)"""
    perfiles = serializers.SerializerMethodField()
    
    class Meta:
        model = Usuario
        fields = ['id', 'username', 'nombre', 'email', 'estado', 'creado_en', 'is_active', 'is_staff', 'perfiles']
        read_only_fields = ['id', 'creado_en']
    
    def get_perfiles(self, obj):
        """Obtener los perfiles del usuario (id y nombre)"""
        perfiles = obj.get_perfiles()
        return [{'id': p.id, 'nombre': p.nombre} for p in perfiles]


class TipoClienteSerializer(serializers.ModelSerializer):
    """Serializer para el modelo TipoCliente"""
    clientes_count = serializers.SerializerMethodField()
    
    class Meta:
        model = TipoCliente
        fields = ['id', 'nombre', 'descripcion', 'estado', 'creado_en', 'clientes_count']
        read_only_fields = ['id', 'creado_en']
    
    def get_clientes_count(self, obj):
        return obj.clientes.count()


class ClienteSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Cliente"""
    tipo_cliente_nombre = serializers.CharField(source='tipo_cliente.nombre', read_only=True)
    
    class Meta:
        model = Cliente
        fields = [
            'id', 'nombre', 'tipo_cliente', 'tipo_cliente_nombre', 'tipo_persona',
            'documento_identidad', 'dni', 'ruc', 'direccion', 'telefono', 'email', 
            'creado_en', 'usuario'
        ]
        read_only_fields = ['id', 'creado_en']
    
    def create(self, validated_data):
        """Crear cliente asegurando que documento_identidad se guarde"""
        return Cliente.objects.create(**validated_data)
    
    def update(self, instance, validated_data):
        """Actualizar cliente asegurando que documento_identidad se guarde"""
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class ConsultaSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Consulta"""
    tipo_cliente_nombre = serializers.CharField(source='tipo_cliente.nombre', read_only=True)
    subconsultas_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Consulta
        fields = ['id', 'nombre', 'tipo_cliente', 'tipo_cliente_nombre', 'descripcion', 'estado', 'creado_en', 'subconsultas_count']
        read_only_fields = ['id', 'creado_en']
    
    def get_subconsultas_count(self, obj):
        return obj.subconsultas.count()


class SubConsultaSerializer(serializers.ModelSerializer):
    """Serializer para el modelo SubConsulta"""
    consulta_nombre = serializers.CharField(source='consulta.nombre', read_only=True)
    
    class Meta:
        model = SubConsulta
        fields = ['id', 'consulta', 'consulta_nombre', 'nombre', 'descripcion', 'estado', 'creado_en']
        read_only_fields = ['id', 'creado_en']


class ComponenteSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Componente"""
    class Meta:
        model = Componente
        fields = ['id', 'nombre', 'descripcion']


class PerfilSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Perfil"""
    componentes = ComponenteSerializer(many=True, read_only=True)
    
    class Meta:
        model = Perfil
        fields = ['id', 'nombre', 'descripcion', 'componentes','order','seccion']


class PerfilComponenteSerializer(serializers.ModelSerializer):
    """Serializer para el modelo PerfilComponente"""
    perfil_nombre = serializers.CharField(source='perfil.nombre', read_only=True)
    componente_nombre = serializers.CharField(source='componente.nombre', read_only=True)
    
    class Meta:
        model = PerfilComponente
        fields = ['id', 'perfil', 'componente', 'perfil_nombre', 'componente_nombre']
    
    def validate(self, data):
        """Validar que no exista duplicado de perfil-componente"""
        if PerfilComponente.objects.filter(
            perfil=data['perfil'], 
            componente=data['componente']
        ).exists():
            raise serializers.ValidationError(
                "Esta combinación de perfil y componente ya existe."
            )
        return data


class PerfilUsuarioSerializer(serializers.ModelSerializer):
    """Serializer para el modelo PerfilUsuario"""
    perfil_nombre = serializers.CharField(source='perfil.nombre', read_only=True)
    usuario_nombre = serializers.CharField(source='usuario.nombre', read_only=True)
    usuario_email = serializers.CharField(source='usuario.email', read_only=True)
    
    class Meta:
        model = PerfilUsuario
        fields = ['id', 'perfil', 'usuario', 'perfil_nombre', 'usuario_nombre', 'usuario_email']
    
    def validate(self, data):
        """Validar que no exista duplicado de perfil-usuario"""
        if PerfilUsuario.objects.filter(
            perfil=data['perfil'], 
            usuario=data['usuario']
        ).exists():
            raise serializers.ValidationError(
                "Esta combinación de perfil y usuario ya existe."
            )
        return data


# Serializers para listados con información relacionada
class UsuarioListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listados de usuarios"""
    perfiles = serializers.SerializerMethodField()
    
    class Meta:
        model = Usuario
        fields = ['id', 'username', 'nombre', 'email', 'estado', 'perfiles']
    
    def get_perfiles(self, obj):
        """Obtener los perfiles del usuario (id y nombre)"""
        perfiles = obj.get_perfiles()
        return [{'id': p.id, 'nombre': p.nombre} for p in perfiles]


class ClienteListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listados de clientes"""
    tipo_cliente_nombre = serializers.CharField(source='tipo_cliente.nombre', read_only=True)
    
    class Meta:
        model = Cliente
        fields = [
            'id', 'nombre', 'tipo_cliente_nombre', 'tipo_persona',
            'documento_identidad', 'dni', 'ruc', 'email', 'telefono', 'creado_en'
        ]


class PerfilListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listados de perfiles"""
    class Meta:
        model = Perfil
        fields = ['id', 'nombre', 'descripcion', 'estado']


# ==================== SERIALIZERS PARA CATÁLOGOS ====================

class PrioritySerializer(serializers.ModelSerializer):
    """Serializer para el modelo Priority"""
    class Meta:
        model = Priority
        fields = ['id', 'code', 'name', 'order', 'color', 'is_active']


class TicketStatusSerializer(serializers.ModelSerializer):
    """Serializer para el modelo TicketStatus"""
    class Meta:
        model = TicketStatus
        fields = ['id', 'code', 'name', 'description', 'is_final', 'color', 'is_active']


class ChannelSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Channel"""
    class Meta:
        model = Channel
        fields = ['id', 'code', 'name', 'description', 'is_active']


class EventKindSerializer(serializers.ModelSerializer):
    """Serializer para el modelo EventKind"""
    class Meta:
        model = EventKind
        fields = ['id', 'code', 'name', 'description', 'icon', 'color', 'is_active']


class ChatPlatformSerializer(serializers.ModelSerializer):
    """Serializer para el modelo ChatPlatform"""
    class Meta:
        model = ChatPlatform
        fields = ['id', 'code', 'name', 'description', 'is_active']


# ==================== SERIALIZERS PARA EQUIPOS Y AGENTES ====================

class TeamSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Team"""
    class Meta:
        model = Team
        fields = [
            'id', 'name', 'description', 'business_hours_start', 'business_hours_end',
            'works_mon', 'works_tue', 'works_wed', 'works_thu', 'works_fri',
            'works_sat', 'works_sun', 'created_at', 'updated_at'
        ]


class TeamListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listados de equipos"""
    class Meta:
        model = Team
        fields = ['id', 'name', 'description']


class AgentSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Agent"""
    user_name = serializers.CharField(source='user.nombre', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    teams_names = serializers.StringRelatedField(source='teams', many=True, read_only=True)
    
    class Meta:
        model = Agent
        fields = ['id', 'user', 'user_name', 'user_email', 'teams', 'teams_names', 'active', 'created_at', 'updated_at']


class AgentListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listados de agentes"""
    user_name = serializers.CharField(source='user.nombre', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = Agent
        fields = ['id', 'user_name', 'user_email', 'active']


# ==================== SERIALIZERS PARA CATEGORÍAS ====================

class CategorySerializer(serializers.ModelSerializer):
    """Serializer para el modelo Category"""
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    children_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'parent', 'parent_name', 'description', 'children_count', 'created_at', 'updated_at']
    
    def get_children_count(self, obj):
        return obj.children.count()


class CategoryListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listados de categorías"""
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'parent_name']


# ==================== SERIALIZERS PARA SLA ====================

class SLAPolicySerializer(serializers.ModelSerializer):
    """Serializer para el modelo SLAPolicy"""
    team_name = serializers.CharField(source='team.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    priority_name = serializers.CharField(source='priority.name', read_only=True)
    
    class Meta:
        model = SLAPolicy
        fields = [
            'id', 'team', 'team_name', 'category', 'category_name', 'priority', 'priority_name',
            'response_time', 'resolve_time', 'active', 'created_at', 'updated_at'
        ]


# ==================== SERIALIZERS PARA TICKETS ====================

class HistorialTicketStatusSerializer(serializers.ModelSerializer):
    """Serializer para el modelo HistorialTicketStatus"""
    estado_nombre = serializers.CharField(source='estado.name', read_only=True)
    ticket_number = serializers.CharField(source='ticket.number', read_only=True)
    
    class Meta:
        model = HistorialTicketStatus
        fields = ['id', 'ticket', 'ticket_number', 'estado', 'estado_nombre', 'descripcion', 'justificacion', 'cambiado_por_id', 'fecha_cambio']
        read_only_fields = ['id', 'fecha_cambio']


class TicketSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Ticket"""
    requester_name = serializers.CharField(source='requester.nombre', read_only=True)
    requester_email = serializers.CharField(source='requester.email', read_only=True)
    cliente_nombre = serializers.CharField(source='cliente.nombre', read_only=True)
    agent_name = serializers.CharField(source='agent.user.nombre', read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    sub_consulta_nombre = serializers.CharField(source='sub_consulta.nombre', read_only=True)
    consulta_nombre = serializers.CharField(source='sub_consulta.consulta.nombre', read_only=True)
    priority_name = serializers.CharField(source='priority.name', read_only=True)
    priority_color = serializers.CharField(source='priority.color', read_only=True)
    status_name = serializers.CharField(source='status.name', read_only=True)
    status_color = serializers.CharField(source='status.color', read_only=True)
    channel_name = serializers.CharField(source='channel.name', read_only=True)
    historial = HistorialTicketStatusSerializer(source='historialticketstatus_set', many=True, read_only=True)
    
    class Meta:
        model = Ticket
        fields = [
            'id', 'number', 'title', 'description', 'requester', 'requester_name', 'requester_email',
            'cliente', 'cliente_nombre', 'team', 'team_name', 'agent', 'agent_name', 
            'category', 'category_name', 'sub_consulta', 'sub_consulta_nombre', 'consulta_nombre',
            'priority', 'priority_name', 'priority_color', 'status', 'status_name', 'status_color',
            'channel', 'channel_name', 'sla_policy', 'first_response_due_at', 'resolve_due_at',
            'first_responded_at', 'resolved_at', 'closed_at', 'is_sla_response_breached',
            'is_sla_resolve_breached', 'tags', 'extra', 'historial', 'created_at', 'updated_at'
        ]


class TicketListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listados de tickets"""
    requester_name = serializers.CharField(source='requester.nombre', read_only=True)
    cliente_nombre = serializers.CharField(source='cliente.nombre', read_only=True)
    agent_name = serializers.CharField(source='agent.user.nombre', read_only=True)
    team_name = serializers.CharField(source='team.name', read_only=True)
    sub_consulta_nombre = serializers.CharField(source='sub_consulta.nombre', read_only=True)
    priority_name = serializers.CharField(source='priority.name', read_only=True)
    priority_color = serializers.CharField(source='priority.color', read_only=True)
    status_name = serializers.CharField(source='status.name', read_only=True)
    status_color = serializers.CharField(source='status.color', read_only=True)
    channel_name = serializers.CharField(source='channel.name', read_only=True)
    
    class Meta:
        model = Ticket
        fields = [
            'id', 'number', 'title', 'requester_name', 'cliente_nombre', 'agent_name', 'team_name',
            'sub_consulta_nombre', 'priority_name', 'priority_color', 'status_name', 'status_color',
            'created_at', 'is_sla_response_breached', 'is_sla_resolve_breached','channel_name'
        ]


class TicketCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear tickets"""
    class Meta:
        model = Ticket
        fields = [
           'id', 'title', 'description', 'requester', 'cliente', 'team', 'agent', 'category',
            'sub_consulta', 'priority', 'status', 'channel', 'tags', 'extra','number'
        ]
    def create(self, validated_data):
        return Ticket.objects.create(**validated_data)


# ==================== SERIALIZERS PARA PARTICIPANTES Y EVENTOS ====================

class TicketParticipantSerializer(serializers.ModelSerializer):
    """Serializer para el modelo TicketParticipant"""
    user_name = serializers.CharField(source='user.nombre', read_only=True)
    user_email = serializers.CharField(source='user.email', read_only=True)
    
    class Meta:
        model = TicketParticipant
        fields = ['id', 'ticket', 'user', 'user_name', 'user_email', 'is_requester', 'is_watcher', 'created_at', 'updated_at']


class TicketEventSerializer(serializers.ModelSerializer):
    """Serializer para el modelo TicketEvent"""
    actor_name = serializers.CharField(source='actor.nombre', read_only=True)
    kind_name = serializers.CharField(source='kind.name', read_only=True)
    kind_icon = serializers.CharField(source='kind.icon', read_only=True)
    kind_color = serializers.CharField(source='kind.color', read_only=True)
    
    class Meta:
        model = TicketEvent
        fields = [
            'id', 'ticket', 'actor', 'actor_name', 'kind', 'kind_name', 'kind_icon', 'kind_color',
            'from_value', 'to_value', 'note', 'created_at'
        ]


class TicketCommentSerializer(serializers.ModelSerializer):
    """Serializer para el modelo TicketComment"""
    author_name = serializers.CharField(source='author.nombre', read_only=True)
    
    class Meta:
        model = TicketComment
        fields = ['id', 'ticket', 'author', 'author_name', 'body', 'is_internal', 'created_at', 'updated_at']


class TicketAttachmentSerializer(serializers.ModelSerializer):
    """Serializer para el modelo TicketAttachment"""
    uploader_name = serializers.CharField(source='uploader.nombre', read_only=True)
    
    class Meta:
        model = TicketAttachment
        fields = ['id', 'ticket', 'uploader', 'uploader_name', 'file', 'mime', 'size', 'created_at', 'updated_at']


class SatisfactionSurveySerializer(serializers.ModelSerializer):
    """Serializer para el modelo SatisfactionSurvey"""
    class Meta:
        model = SatisfactionSurvey
        fields = ['id', 'ticket', 'rating', 'comment', 'meta', 'created_at', 'updated_at']


# ==================== SERIALIZERS PARA CHAT ====================

class ChatSessionSerializer(serializers.ModelSerializer):
    """Serializer para el modelo ChatSession"""
    platform_name = serializers.CharField(source='platform.name', read_only=True)
    user_name = serializers.CharField(source='user.nombre', read_only=True)
    
    class Meta:
        model = ChatSession
        fields = [
            'id', 'platform', 'platform_name', 'external_session_id', 'phone_e164',
            'user', 'user_name', 'is_active', 'last_activity', 'extra', 'created_at', 'updated_at'
        ]


class ChatMessageSerializer(serializers.ModelSerializer):
    """Serializer para el modelo ChatMessage"""
    session_platform = serializers.CharField(source='session.platform.name', read_only=True)
    
    class Meta:
        model = ChatMessage
        fields = [
            'id', 'session', 'session_platform', 'direction', 'text', 'payload',
            'provider_message_id', 'intent', 'entities', 'related_ticket', 'created_at'
        ]


class TicketSourceLinkSerializer(serializers.ModelSerializer):
    """Serializer para el modelo TicketSourceLink"""
    class Meta:
        model = TicketSourceLink
        fields = ['id', 'ticket', 'session', 'first_message', 'metadata', 'created_at', 'updated_at']


class UbigeoSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Ubigeo"""
    class Meta:
        model = Ubigeo
        fields = ['id', 'distrito', 'provincia', 'departamento']


class AgenciaSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Agencia"""
    position = serializers.SerializerMethodField()
    
    class Meta:
        model = Agencia
        fields = ['id', 'nombre_agencia', 'direccion', 'fecha', 'coordenada', 'creado_en', 'position']
        read_only_fields = ['id', 'creado_en']
    
    def get_position(self, obj):
        """Convierte la coordenada string a objeto {lat, lng} para el mapa"""
        if obj.coordenada:
            try:
                # Asume formato "lat, lng" o "lat,lng"
                coords = obj.coordenada.replace(' ', '').split(',')
                if len(coords) == 2:
                    return {
                        'lat': float(coords[0]),
                        'lng': float(coords[1])
                    }
            except (ValueError, AttributeError):
                pass
        return None


class LocalSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Local (lectura)"""
    ubigeo = UbigeoSerializer(read_only=True)
    
    class Meta:
        model = Local
        fields = ['id', 'ubigeo', 'direccion', 'area', 'nro_pisos', 'uso']


class LocalCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear/actualizar Local (permite escribir ubigeo)"""
    class Meta:
        model = Local
        fields = ['id', 'ubigeo', 'direccion', 'area', 'nro_pisos', 'uso']


class ContratoSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Contrato"""
    arrendador = ClienteListSerializer(read_only=True)
    arrendatario = ClienteListSerializer(read_only=True)
    local = LocalSerializer(read_only=True)
    
    class Meta:
        model = Contrato
        fields = [
            'id', 'nombre', 'arrendador', 'arrendatario', 'local',
            'fecha_inicio', 'fecha_fin', 'plazo_meses', 'tipo_moneda',
            'renta_mensual_inicial', 'cada_incrementa_mes', 'procentaje_incremento',
            'monto_mensual', 'monto_garantia', 'nro_meses_adelanto',
            'con_impuesto_renta', 'porcentaje_impuesto_renta', 'otros_detalles',
            'estado', 'creado_en', 'estado_carga', 'monto_adelanto', 'renta_mensual_actual',
            'incremento_renta', 'mesesGracia',
            'tipo_incremento', 'porcentaje_incremento_mes', 'inicio_incremento_mes',
            'fin_incremento_mes', 'frecuencia_incremento_meses'
        ]


class ContratoCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear Contratos"""
    class Meta:
        model = Contrato
        fields = [
            'nombre', 'arrendador', 'arrendatario', 'local',
            'fecha_inicio', 'fecha_fin', 'plazo_meses', 'tipo_moneda',
            'renta_mensual_inicial', 'cada_incrementa_mes', 'procentaje_incremento',
            'monto_mensual', 'monto_garantia', 'nro_meses_adelanto',
            'con_impuesto_renta', 'porcentaje_impuesto_renta', 'otros_detalles',
            'estado', 'monto_adelanto', 'renta_mensual_actual', 'incremento_renta',
            'mesesGracia',
            'tipo_incremento', 'porcentaje_incremento_mes', 'inicio_incremento_mes',
            'fin_incremento_mes', 'frecuencia_incremento_meses'
        ]


class ContratoWebhookSerializer(serializers.Serializer):
    """Serializer para validar datos del webhook de contratos"""
    contrato_id = serializers.IntegerField(required=True)
    estado_carga = serializers.CharField(required=False, allow_blank=True)
    arrendatario = serializers.CharField(required=True)
    ruc_arrendatario = serializers.CharField(required=False, allow_blank=True)
    direccion_arrendatario = serializers.CharField(required=False, allow_blank=True)
    telefono_arrendatario = serializers.CharField(required=False, allow_blank=True)
    arrendador = serializers.CharField(required=True)
    ruc_arrendador = serializers.CharField(required=False, allow_blank=True)
    direccion_arrendador = serializers.CharField(required=False, allow_blank=True)
    telefono_arrendador = serializers.CharField(required=False, allow_blank=True)
    direccion_local = serializers.CharField(required=True)
    distrito = serializers.CharField(required=True)
    provincia = serializers.CharField(required=True)
    departamento = serializers.CharField(required=True)
    area = serializers.CharField(required=False, allow_blank=True)
    nro_pisos = serializers.CharField(required=False, allow_blank=True)
    plazo = serializers.CharField(required=False, allow_blank=True)
    plazo_meses = serializers.CharField(required=False, allow_blank=True)
    fecha_firma_contrato = serializers.CharField(required=False, allow_blank=True)
    fecha_inicio = serializers.CharField(required=False, allow_blank=True)
    fecha_fin = serializers.CharField(required=False, allow_blank=True)
    monto_garantia = serializers.CharField(required=False, allow_blank=True)
    tipo_moneda = serializers.CharField(required=False, allow_blank=True)
    monto_mensual = serializers.CharField(required=False, allow_blank=True)
    monto_adelanto = serializers.CharField(required=False, allow_blank=True)
    nro_meses_adelanto = serializers.CharField(required=False, allow_blank=True)
    monto_contrato = serializers.CharField(required=False, allow_blank=True)
    con_impuesto_renta = serializers.CharField(required=False, allow_blank=True)
    porcentaje_impuesto_renta = serializers.CharField(required=False, allow_blank=True)
    renta_mensual_actual = serializers.CharField(required=False, allow_blank=True)
    incremento_renta = serializers.CharField(required=False, allow_blank=True)
    renta_mensual_del_ultimo_periodo = serializers.CharField(required=False, allow_blank=True)
    agencia = serializers.CharField(required=False, allow_blank=True)
    c_f = serializers.CharField(required=False, allow_blank=True)
    alquiler_actual = serializers.CharField(required=False, allow_blank=True)
    reduccion_proyectada = serializers.CharField(required=False, allow_blank=True)
    comision = serializers.CharField(required=False, allow_blank=True)
    rebaja_a = serializers.CharField(required=False, allow_blank=True)
    nombre_cliente = serializers.CharField(required=False, allow_blank=True)
    nombre_cliente1 = serializers.CharField(required=False, allow_blank=True)
    nombre_cliente2 = serializers.CharField(required=False, allow_blank=True)
    dni = serializers.CharField(required=False, allow_blank=True)
    dni1 = serializers.CharField(required=False, allow_blank=True)
    dni2 = serializers.CharField(required=False, allow_blank=True)
    fecha_contrato = serializers.CharField(required=False, allow_blank=True)
    tasa_interes = serializers.CharField(required=False, allow_blank=True)
    direccion = serializers.CharField(required=False, allow_blank=True)
    otros_detalles = serializers.CharField(required=False, allow_blank=True)

# ---------------------------
# Propuestas de Renta
# ---------------------------

class PropuestaRentaSerializer(serializers.ModelSerializer):
    """Serializer para PropuestaRenta"""
    contrato_id = serializers.IntegerField(source='contrato.id', read_only=True)
    contrato_nombre = serializers.CharField(source='contrato.nombre', read_only=True, allow_null=True)
    cliente_nombre = serializers.CharField(source='contrato.arrendatario.nombre', read_only=True)
    usuario_nombre = serializers.CharField(source='usuario.nombre', read_only=True, allow_null=True)
    ahorro_total = serializers.SerializerMethodField()
    
    # Campos opcionales que se pueden calcular
    renta_mensual_actual = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        allow_null=True
    )
    total_proyectado_actual = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        allow_null=True
    )
    ahorro_porcentaje_proyectado = serializers.DecimalField(
        max_digits=5,
        decimal_places=4,
        required=False,
        allow_null=True
    )
    
    class Meta:
        model = PropuestaRenta
        fields = [
            'id',
            'usuario',
            'usuario_nombre',
            'contrato',
            'contrato_id',
            'contrato_nombre',
            'cliente_nombre',
            'renta_mensual_actual',
            'renta_mensual_propuesta',
            'plazo_meses_actual',
            'plazo_meses_reduccion',
            'total_proyectado_actual',
            'total_proyectado_propuesta',
            'ahorro_porcentaje_proyectado',
            'ahorro_total',
            'comision_negociador',
            'tipo_moneda',
            'estado',
            'tipo',
            'desde_rango',
            'hasta_rango',
            'creado_en',
            'actualizado_en',
        ]
        read_only_fields = [
            'id',
            'usuario_nombre',
            'contrato_id',
            'contrato_nombre',
            'cliente_nombre',
            'creado_en',
            'actualizado_en',
        ]
    
    def get_ahorro_total(self, obj):
        """Calcula el ahorro total"""
        if obj.total_proyectado_actual and obj.total_proyectado_propuesta:
            return obj.total_proyectado_actual - obj.total_proyectado_propuesta
        return 0


# ---------------------------
# Serializers para Propuestas Avanzadas
# ---------------------------

class HistorialPropuestaSerializer(serializers.ModelSerializer):
    """Serializer para HistorialPropuesta"""
    usuario_nombre = serializers.CharField(source='usuario.first_name', read_only=True)
    
    class Meta:
        model = HistorialPropuesta
        fields = ['id', 'propuesta', 'tipo_cambio', 'estado_anterior', 'estado_nuevo', 
                  'comentario', 'usuario', 'usuario_nombre', 'creado_en']
        read_only_fields = ['id', 'creado_en']


class TagPropuestaSerializer(serializers.ModelSerializer):
    """Serializer para TagPropuesta"""
    class Meta:
        model = TagPropuesta
        fields = ['id', 'nombre', 'color', 'descripcion', 'activo', 'creado_en']
        read_only_fields = ['id', 'creado_en']


class PropuestaTagSerializer(serializers.ModelSerializer):
    """Serializer para PropuestaTag"""
    tag_nombre = serializers.CharField(source='tag.nombre', read_only=True)
    tag_color = serializers.CharField(source='tag.color', read_only=True)
    
    class Meta:
        model = PropuestaTag
        fields = ['id', 'propuesta', 'tag', 'tag_nombre', 'tag_color', 'asignado_en']
        read_only_fields = ['id', 'asignado_en']


class NotificacionPropuestaSerializer(serializers.ModelSerializer):
    """Serializer para NotificacionPropuesta"""
    usuario_nombre = serializers.CharField(source='usuario.first_name', read_only=True)
    
    class Meta:
        model = NotificacionPropuesta
        fields = ['id', 'propuesta', 'tipo', 'titulo', 'mensaje', 'usuario', 'usuario_nombre', 
                  'leido', 'creado_en']
        read_only_fields = ['id', 'creado_en']


class PropuestaRentaDetalladoSerializer(serializers.ModelSerializer):
    """Serializer detallado para PropuestaRenta con historial, tags y notificaciones"""
    contrato = ContratoSerializer(read_only=True)
    ahorro_total = serializers.SerializerMethodField()
    historial = HistorialPropuestaSerializer(many=True, read_only=True)
    tags = PropuestaTagSerializer(many=True, read_only=True)
    notificaciones = NotificacionPropuestaSerializer(many=True, read_only=True)
    
    class Meta:
        model = PropuestaRenta
        fields = ['id', 'contrato', 'renta_mensual_actual', 'renta_mensual_propuesta',
                  'plazo_meses_actual', 'plazo_meses_actual', 'total_proyectado_actual',
                  'total_proyectado_propuesta', 'ahorro_porcentaje_proyectado', 'ahorro_total', 'comision_negociador',
                  'tipo_moneda', 'estado', 'tipo', 'creado_en', 'actualizado_en', 'historial', 'tags', 'notificaciones']
        read_only_fields = ['id', 'creado_en', 'actualizado_en', 'historial', 'tags', 'notificaciones']
    
    def get_ahorro_total(self, obj):
        """Calcula el ahorro total"""
        return obj.total_proyectado_actual - obj.total_proyectado_propuesta

# ==================== PROPUESTAS DE RENTA ====================

class PropuestaRentaSerializer(serializers.ModelSerializer):
    """Serializer para propuestas de renta"""
    ahorro_total = serializers.SerializerMethodField()
    # Convertir DecimalFields a float para compatibilidad JSON
    renta_mensual_actual = serializers.SerializerMethodField()
    renta_mensual_propuesta = serializers.SerializerMethodField()
    total_proyectado_actual = serializers.SerializerMethodField()
    total_proyectado_propuesta = serializers.SerializerMethodField()
    ahorro_porcentaje_proyectado = serializers.SerializerMethodField()
    comision_negociador = serializers.SerializerMethodField()
    
    class Meta:
        model = PropuestaRenta
        fields = [
            'id', 'usuario', 'contrato', 'renta_mensual_actual', 'renta_mensual_propuesta',
            'plazo_meses_actual', 'plazo_meses_reduccion', 'total_proyectado_actual',
            'total_proyectado_propuesta', 'ahorro_total', 'ahorro_porcentaje_proyectado', 'comision_negociador',
            'tipo_moneda', 'estado', 'tipo', 'desde_rango', 'hasta_rango', 'creado_en', 'actualizado_en'
        ]
        read_only_fields = ['id', 'creado_en', 'actualizado_en', 'ahorro_total']
    
    def get_ahorro_total(self, obj):
        """Calcula el ahorro total como float"""
        if obj.total_proyectado_actual and obj.total_proyectado_propuesta:
            return float(obj.total_proyectado_actual - obj.total_proyectado_propuesta)
        return 0
    
    def get_renta_mensual_actual(self, obj):
        """Convierte a float"""
        return float(obj.renta_mensual_actual) if obj.renta_mensual_actual else 0
    
    def get_renta_mensual_propuesta(self, obj):
        """Convierte a float"""
        return float(obj.renta_mensual_propuesta) if obj.renta_mensual_propuesta else 0
    
    def get_total_proyectado_actual(self, obj):
        """Convierte a float"""
        return float(obj.total_proyectado_actual) if obj.total_proyectado_actual else 0
    
    def get_total_proyectado_propuesta(self, obj):
        """Convierte a float"""
        return float(obj.total_proyectado_propuesta) if obj.total_proyectado_propuesta else 0
    
    def get_ahorro_porcentaje_proyectado(self, obj):
        """Convierte a float"""
        return float(obj.ahorro_porcentaje_proyectado) if obj.ahorro_porcentaje_proyectado else 0
    
    def get_comision_negociador(self, obj):
        """Convierte a float"""
        return float(obj.comision_negociador) if obj.comision_negociador else 0


class PropuestaRentaCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear propuestas de renta"""
    desde_rango = serializers.IntegerField(required=False, allow_null=True)
    hasta_rango = serializers.IntegerField(required=False, allow_null=True)
    
    class Meta:
        model = PropuestaRenta
        fields = [
            'usuario', 'contrato', 'renta_mensual_actual', 'renta_mensual_propuesta',
            'plazo_meses_actual', 'plazo_meses_reduccion', 'total_proyectado_actual',
            'total_proyectado_propuesta', 'ahorro_porcentaje_proyectado', 'comision_negociador',
            'tipo_moneda', 'estado', 'tipo', 'desde_rango', 'hasta_rango'
        ]
    
    def validate(self, data):
        """Validaciones adicionales"""
        # Calcular renta_mensual_actual si no viene
        contrato = data.get('contrato')
        if contrato and not data.get('renta_mensual_actual'):
            data['renta_mensual_actual'] = contrato.monto_mensual or 0
        
        # Calcular total_proyectado_actual si no viene
        if not data.get('total_proyectado_actual'):
            renta_original = data.get('renta_mensual_actual', 0)
            plazo_original = data.get('plazo_meses_actual', 0)
            data['total_proyectado_actual'] = (renta_original or 0) * (plazo_original or 1)
        
        # Calcular ahorro_porcentaje_proyectado si no viene
        if data.get('ahorro_porcentaje_proyectado') is None:
            total_proyectado_actual = data.get('total_proyectado_actual', 0)
            total_proyectado_propuesta = data.get('total_proyectado_propuesta', 0)
            if total_proyectado_actual and total_proyectado_actual > 0:
                ahorro = ((total_proyectado_actual - total_proyectado_propuesta) / total_proyectado_actual) * 100
                data['ahorro_porcentaje_proyectado'] = round(ahorro, 4)
            else:
                data['ahorro_porcentaje_proyectado'] = 0
        
        return data


class PropuestaRentaListSerializer(serializers.ModelSerializer):
    """Serializer para listar propuestas de renta"""
    contrato_nombre = serializers.CharField(source='contrato.nombre', read_only=True, allow_null=True)
    contrato_arrendatario = serializers.CharField(source='contrato.arrendatario.nombre', read_only=True)
    contrato_arrendatario_documento = serializers.CharField(source='contrato.arrendatario.documento_identidad', read_only=True, allow_null=True)
    usuario_nombre = serializers.CharField(source='usuario.nombre', read_only=True, allow_null=True)
    ahorro_total = serializers.SerializerMethodField()
    # Convertir DecimalFields a float
    renta_mensual_propuesta = serializers.SerializerMethodField()
    total_proyectado_propuesta = serializers.SerializerMethodField()
    ahorro_porcentaje_proyectado = serializers.SerializerMethodField()
    comision_negociador = serializers.SerializerMethodField()
    
    class Meta:
        model = PropuestaRenta
        fields = [
            'id', 'usuario', 'usuario_nombre', 'contrato', 'contrato_nombre', 'contrato_arrendatario', 
            'contrato_arrendatario_documento', 'renta_mensual_propuesta','renta_mensual_actual',
            'plazo_meses_actual', 'plazo_meses_reduccion', 'total_proyectado_actual',
            'total_proyectado_propuesta', 'ahorro_total', 'ahorro_porcentaje_proyectado', 'comision_negociador',
            'tipo_moneda', 'estado', 'tipo', 'desde_rango', 'hasta_rango', 'creado_en'
        ]
        read_only_fields = ['id', 'usuario_nombre', 'contrato_nombre', 'creado_en']
    
    def get_ahorro_total(self, obj):
        """Calcula el ahorro total"""
        if obj.total_proyectado_actual and obj.total_proyectado_propuesta:
            return float(obj.total_proyectado_actual - obj.total_proyectado_propuesta)
        return 0
    
    def get_renta_mensual_propuesta(self, obj):
        """Convierte a float"""
        return float(obj.renta_mensual_propuesta) if obj.renta_mensual_propuesta else 0
    
    def get_total_proyectado_propuesta(self, obj):
        """Convierte a float"""
        return float(obj.total_proyectado_propuesta) if obj.total_proyectado_propuesta else 0
    
    def get_ahorro_porcentaje_proyectado(self, obj):
        """Convierte a float"""
        return float(obj.ahorro_porcentaje_proyectado) if obj.ahorro_porcentaje_proyectado else 0
    
    def get_comision_negociador(self, obj):
        """Convierte a float"""
        return float(obj.comision_negociador) if obj.comision_negociador else 0


class HistorialPropuestaSerializer(serializers.ModelSerializer):
    """Serializer para historial de propuestas"""
    usuario_nombre = serializers.CharField(source='usuario.username', read_only=True)
    
    class Meta:
        model = HistorialPropuesta
        fields = [
            'id', 'propuesta', 'tipo_cambio', 'estado_anterior', 'estado_nuevo',
            'comentario', 'usuario', 'usuario_nombre', 'creado_en'
        ]
        read_only_fields = ['id', 'creado_en']


class TagPropuestaSerializer(serializers.ModelSerializer):
    """Serializer para tags de propuestas"""
    
    class Meta:
        model = TagPropuesta
        fields = ['id', 'nombre', 'color', 'descripcion', 'activo', 'creado_en']
        read_only_fields = ['id', 'creado_en']


class PropuestaTagSerializer(serializers.ModelSerializer):
    """Serializer para relación propuesta-tag"""
    tag_nombre = serializers.CharField(source='tag.nombre', read_only=True)
    tag_color = serializers.CharField(source='tag.color', read_only=True)
    
    class Meta:
        model = PropuestaTag
        fields = ['id', 'propuesta', 'tag', 'tag_nombre', 'tag_color', 'asignado_en']
        read_only_fields = ['id', 'asignado_en']


class NotificacionPropuestaSerializer(serializers.ModelSerializer):
    """Serializer para notificaciones de propuestas"""
    usuario_nombre = serializers.CharField(source='usuario.username', read_only=True)
    
    class Meta:
        model = NotificacionPropuesta
        fields = [
            'id', 'propuesta', 'tipo', 'titulo', 'mensaje', 'usuario',
            'usuario_nombre', 'leido', 'creado_en'
        ]
        read_only_fields = ['id', 'creado_en', 'usuario']


class BonificacionSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Bonificacion"""
    
    class Meta:
        model = bonificacion
        fields = ['id', 'nombre', 'descripcion', 'estado', 'monto', 'creado_en']
        read_only_fields = ['id', 'creado_en']


# ==================== DOCUMENTOS DE CONTRATO ====================

class DocumentoContratoSerializer(serializers.ModelSerializer):
    """Serializer para documentos de contrato"""
    tipo_documento_display = serializers.CharField(
        source='get_tipo_documento_display',
        read_only=True
    )
    nombre_archivo = serializers.SerializerMethodField()
    contrato_id = serializers.IntegerField(source='contrato.id', read_only=True)
    nombre_contrato = serializers.CharField(
        source='contrato.nombre',
        read_only=True
    )
    arrendador_nombre = serializers.CharField(
        source='contrato.arrendador.nombre',
        read_only=True
    )
    arrendador_documento = serializers.SerializerMethodField()
    
    class Meta:
        model = DocumentoContrato
        fields = [
            'id', 'contrato', 'contrato_id', 'nombre_contrato',
            'arrendador_nombre', 'arrendador_documento',
            'tipo_documento', 'tipo_documento_display', 'ruta_archivo',
            'nombre_archivo', 'url_contrato', 'url_cronograma',
            'fecha_subida'
        ]
        read_only_fields = [
            'id', 'fecha_subida', 'contrato_id', 'nombre_contrato',
            'arrendador_nombre', 'arrendador_documento'
        ]
    
    def get_nombre_archivo(self, obj):
        """Obtiene el nombre del archivo"""
        return obj.nombre_archivo
    
    def get_arrendador_documento(self, obj):
        """Obtiene el documento de identidad del arrendador (documento_identidad, dni o ruc)"""
        arrendador = obj.contrato.arrendador
        # Prioridad: documento_identidad > dni > ruc
        if arrendador.documento_identidad:
            return arrendador.documento_identidad
        elif arrendador.dni:
            return arrendador.dni
        elif arrendador.ruc:
            return arrendador.ruc
        return None

