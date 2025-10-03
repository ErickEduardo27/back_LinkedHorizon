from rest_framework import serializers
from .models import Usuario, Cliente, Componente, Perfil, PerfilComponente, PerfilUsuario


class UsuarioSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Usuario"""
    class Meta:
        model = Usuario
        fields = ['id', 'username', 'nombre', 'email', 'estado', 'creado_en', 'is_active', 'is_staff']
        read_only_fields = ['id', 'creado_en']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
        """Crear usuario con contraseña encriptada"""
        password = validated_data.pop('password', None)
        user = Usuario.objects.create(**validated_data)
        if password:
            user.set_password(password)
            user.save()
        return user

    def update(self, instance, validated_data):
        """Actualizar usuario con contraseña encriptada si se proporciona"""
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class ClienteSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Cliente"""
    class Meta:
        model = Cliente
        fields = ['id', 'nombre', 'ruc', 'direccion', 'telefono', 'email', 'creado_en']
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
        fields = ['id', 'nombre', 'descripcion', 'componentes']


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
    class Meta:
        model = Usuario
        fields = ['id', 'nombre', 'email', 'estado', 'creado_en']


class ClienteListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listados de clientes"""
    class Meta:
        model = Cliente
        fields = ['id', 'nombre', 'ruc', 'email', 'telefono', 'creado_en']


class PerfilListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listados de perfiles"""
    class Meta:
        model = Perfil
        fields = ['id', 'nombre', 'descripcion']
