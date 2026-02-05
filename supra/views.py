from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView

from .models import Usuario, MapaFigura
from .serializers import (
    UsuarioSerializer, UsuarioCreateSerializer, UsuarioListSerializer,
    MapaFiguraSerializer
)


# ==================== VISTAS DE AUTENTICACIÓN ====================

class RegisterView(APIView):
    """Vista para registro de usuarios"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UsuarioCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, created = Token.objects.get_or_create(user=user)
            
            return Response({
                'message': 'Usuario creado exitosamente',
                'token': token.key,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'nombre': user.nombre,
                    'email': user.email,
                    'estado': user.estado
                }
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """Vista para login de usuarios"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')
        
        if not email or not password:
            return Response(
                {'error': 'Email y contraseña son requeridos'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = authenticate(username=email, password=password)
        if user:
            token, created = Token.objects.get_or_create(user=user)
            
            return Response({
                'message': 'Login exitoso',
                'token': token.key,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'nombre': user.nombre,
                    'email': user.email,
                    'estado': user.estado,
                    'is_staff': user.is_staff
                }
            })
        else:
            return Response(
                {'error': 'Credenciales inválidas'}, 
                status=status.HTTP_401_UNAUTHORIZED
            )


class LogoutView(APIView):
    """Vista para logout de usuarios"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            request.user.auth_token.delete()
            return Response({'message': 'Logout exitoso'}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'error': 'Error al hacer logout'}, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    """Vista para obtener el perfil del usuario autenticado"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        serializer = UsuarioSerializer(request.user)
        return Response(serializer.data)
    
    def put(self, request):
        serializer = UsuarioSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Perfil actualizado exitosamente',
                'user': serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ==================== VIEWSETS ====================

class UsuarioViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Usuario - REQUIERE AUTENTICACIÓN"""
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return UsuarioListSerializer
        elif self.action == 'create':
            return UsuarioCreateSerializer
        return UsuarioSerializer


class MapaFiguraViewSet(viewsets.ModelViewSet):
    """ViewSet para gestionar Figuras del Mapa"""
    queryset = MapaFigura.objects.all()
    serializer_class = MapaFiguraSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None  # Desactivar paginación para devolver todas las figuras
    
    def get_permissions(self):
        """
        Permisos por acción:
        - `activas`: público (para que el mapa del front pueda cargar figuras sin login)
        - resto: requiere autenticación (gestión CRUD)
        """
        if self.action == 'activas':
            return [AllowAny()]
        return super().get_permissions()
    
    def get_queryset(self):
        """Obtener figuras activas o todas según el parámetro"""
        queryset = MapaFigura.objects.all()
        activo = self.request.query_params.get('activo')
        
        if activo is not None:
            if activo.lower() in ['true', '1', 'activas']:
                queryset = queryset.filter(activo=True)
            elif activo.lower() in ['false', '0', 'inactivas']:
                queryset = queryset.filter(activo=False)
        
        return queryset.order_by('-creado_en')
    
    @action(detail=False, methods=['get'])
    def activas(self, request):
        """Obtener solo figuras activas"""
        queryset = MapaFigura.objects.filter(activo=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def activar(self, request, pk=None):
        """Activar una figura"""
        figura = self.get_object()
        figura.activo = True
        figura.save()
        serializer = self.get_serializer(figura)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def desactivar(self, request, pk=None):
        """Desactivar una figura"""
        figura = self.get_object()
        figura.activo = False
        figura.save()
        serializer = self.get_serializer(figura)
        return Response(serializer.data)
