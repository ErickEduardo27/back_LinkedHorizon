from rest_framework import serializers
from .models import Usuario, MapaFigura, Ticket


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

        user = Usuario(**validated_data)
        user.set_password(password)
        user.save()

        return user


class UsuarioSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Usuario (sin password)"""
    
    class Meta:
        model = Usuario
        fields = ['id', 'username', 'nombre', 'email', 'estado', 'creado_en', 'is_active', 'is_staff']
        read_only_fields = ['id', 'creado_en']


class UsuarioListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listar usuarios"""
    
    class Meta:
        model = Usuario
        fields = ['id', 'username', 'nombre', 'email', 'estado', 'creado_en']
        read_only_fields = ['id', 'creado_en']


class MapaFiguraSerializer(serializers.ModelSerializer):
    """Serializer para figuras del mapa"""
    tipo_display = serializers.CharField(
        source='get_tipo_display',
        read_only=True
    )
    
    class Meta:
        model = MapaFigura
        fields = [
            'id', 'nombre', 'coordenadas', 'color', 'tipo', 'tipo_display',
            'descripcion', 'activo', 'creado_en', 'actualizado_en'
        ]
        read_only_fields = ['id', 'creado_en', 'actualizado_en']
    
    def validate_coordenadas(self, value):
        """Validar que las coordenadas sean un array válido"""
        if not isinstance(value, (list, tuple)):
            raise serializers.ValidationError("Las coordenadas deben ser un array")
        return value
    
    def validate_color(self, value):
        """Validar formato de color hexadecimal"""
        if value and not value.startswith('#'):
            raise serializers.ValidationError("El color debe estar en formato hexadecimal (ej: #FF0000)")
        if value and len(value) != 7:
            raise serializers.ValidationError("El color debe tener 7 caracteres (ej: #FF0000)")
        return value


class TicketListSerializer(serializers.ModelSerializer):
    """
    Serializer de listado para Tickets.
    Se usa en WebSockets (consumers/websocket_service) para enviar una lista
    con campos básicos y algunos datos anidados de relaciones.
    """

    requester = serializers.SerializerMethodField()
    cliente = serializers.SerializerMethodField()
    team = serializers.SerializerMethodField()
    agent = serializers.SerializerMethodField()
    category = serializers.SerializerMethodField()
    priority = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    channel = serializers.SerializerMethodField()

    class Meta:
        model = Ticket
        fields = [
            "id",
            "number",
            "title",
            "description",
            "requester",
            "cliente",
            "team",
            "agent",
            "category",
            "priority",
            "status",
            "channel",
            "tags",
            "extra",
            "created_at",
            "updated_at",
        ]

    def _simple_fk(self, obj, *, name_attr="name", extra=None):
        """Convierte un FK a un dict simple (id + name/code/etc.)."""
        if not obj:
            return None
        data = {"id": str(getattr(obj, "id", ""))}
        name_val = getattr(obj, name_attr, None)
        if name_val is not None:
            data[name_attr] = name_val
        if extra:
            for k, v in extra.items():
                data[k] = v
        return data

    def get_requester(self, ticket):
        user = getattr(ticket, "requester", None)
        if not user:
            return None
        return {
            "id": str(getattr(user, "id", "")),
            "nombre": getattr(user, "nombre", None),
            "email": getattr(user, "email", None),
        }

    def get_cliente(self, ticket):
        cliente = getattr(ticket, "cliente", None)
        if not cliente:
            return None
        return {
            "id": str(getattr(cliente, "id", "")),
            "nombre": getattr(cliente, "nombre", None),
            "documento_principal": getattr(cliente, "documento_principal", None),
        }

    def get_team(self, ticket):
        team = getattr(ticket, "team", None)
        return self._simple_fk(team, name_attr="name")

    def get_agent(self, ticket):
        agent = getattr(ticket, "agent", None)
        if not agent:
            return None
        user = getattr(agent, "user", None)
        return {
            "id": str(getattr(agent, "id", "")),
            "user": {
                "id": str(getattr(user, "id", "")) if user else None,
                "nombre": getattr(user, "nombre", None) if user else None,
                "email": getattr(user, "email", None) if user else None,
            },
        }

    def get_category(self, ticket):
        category = getattr(ticket, "category", None)
        return self._simple_fk(category, name_attr="name")

    def get_priority(self, ticket):
        priority = getattr(ticket, "priority", None)
        if not priority:
            return None
        return {
            "id": str(getattr(priority, "id", "")),
            "code": getattr(priority, "code", None),
            "name": getattr(priority, "name", None),
            "color": getattr(priority, "color", None),
            "order": getattr(priority, "order", None),
        }

    def get_status(self, ticket):
        status = getattr(ticket, "status", None)
        if not status:
            return None
        return {
            "id": str(getattr(status, "id", "")),
            "code": getattr(status, "code", None),
            "name": getattr(status, "name", None),
            "is_final": getattr(status, "is_final", None),
        }

    def get_channel(self, ticket):
        channel = getattr(ticket, "channel", None)
        return self._simple_fk(channel, name_attr="name")
