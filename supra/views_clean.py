from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate
from django.db.models import Q
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView
from .models import Usuario, Cliente, Componente, Perfil, PerfilComponente, PerfilUsuario
from .serializers import (
    UsuarioSerializer, UsuarioCreateSerializer, ClienteSerializer, ComponenteSerializer, 
    PerfilSerializer, PerfilComponenteSerializer, PerfilUsuarioSerializer,
    UsuarioListSerializer, ClienteListSerializer, PerfilListSerializer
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
            # Eliminar el token del usuario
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


# ==================== VIEWSETS CON AUTENTICACIÓN ====================

class UsuarioViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Usuario - REQUIERE AUTENTICACIÓN"""
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return UsuarioListSerializer
        return UsuarioSerializer
    
    @action(detail=False, methods=['get'])
    def activos(self, request):
        """Obtener usuarios activos"""
        usuarios = Usuario.objects.filter(estado=True)
        serializer = UsuarioListSerializer(usuarios, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar usuarios por nombre o email"""
        query = request.query_params.get('q', '')
        if query:
            usuarios = Usuario.objects.filter(
                Q(nombre__icontains=query) | Q(email__icontains=query)
            )
        else:
            usuarios = Usuario.objects.all()
        
        serializer = UsuarioListSerializer(usuarios, many=True)
        return Response(serializer.data)


class ClienteViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Cliente - REQUIERE AUTENTICACIÓN"""
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ClienteListSerializer
        return ClienteSerializer
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar clientes por nombre, RUC o email"""
        query = request.query_params.get('q', '')
        if query:
            clientes = Cliente.objects.filter(
                Q(nombre__icontains=query) | 
                Q(ruc__icontains=query) | 
                Q(email__icontains=query)
            )
        else:
            clientes = Cliente.objects.all()
        
        serializer = ClienteListSerializer(clientes, many=True)
        return Response(serializer.data)


class ComponenteViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Componente - REQUIERE AUTENTICACIÓN"""
    queryset = Componente.objects.all()
    serializer_class = ComponenteSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar componentes por nombre"""
        query = request.query_params.get('q', '')
        if query:
            componentes = Componente.objects.filter(nombre__icontains=query)
        else:
            componentes = Componente.objects.all()
        
        serializer = ComponenteSerializer(componentes, many=True)
        return Response(serializer.data)


class PerfilViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Perfil - REQUIERE AUTENTICACIÓN"""
    queryset = Perfil.objects.all()
    serializer_class = PerfilSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return PerfilListSerializer
        return PerfilSerializer
    
    @action(detail=True, methods=['post'])
    def asignar_componente(self, request, pk=None):
        """Asignar un componente a un perfil"""
        perfil = self.get_object()
        componente_id = request.data.get('componente_id')
        
        if not componente_id:
            return Response(
                {'error': 'componente_id es requerido'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            componente = Componente.objects.get(id=componente_id)
            PerfilComponente.objects.create(perfil=perfil, componente=componente)
            return Response({'message': 'Componente asignado correctamente'})
        except Componente.DoesNotExist:
            return Response(
                {'error': 'Componente no encontrado'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['delete'])
    def remover_componente(self, request, pk=None):
        """Remover un componente de un perfil"""
        perfil = self.get_object()
        componente_id = request.data.get('componente_id')
        
        if not componente_id:
            return Response(
                {'error': 'componente_id es requerido'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            perfil_componente = PerfilComponente.objects.get(
                perfil=perfil, 
                componente_id=componente_id
            )
            perfil_componente.delete()
            return Response({'message': 'Componente removido correctamente'})
        except PerfilComponente.DoesNotExist:
            return Response(
                {'error': 'Relación no encontrada'}, 
                status=status.HTTP_404_NOT_FOUND
            )


class PerfilComponenteViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo PerfilComponente - REQUIERE AUTENTICACIÓN"""
    queryset = PerfilComponente.objects.all()
    serializer_class = PerfilComponenteSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def por_perfil(self, request):
        """Obtener componentes de un perfil específico"""
        perfil_id = request.query_params.get('perfil_id')
        if perfil_id:
            relaciones = PerfilComponente.objects.filter(perfil_id=perfil_id)
            serializer = PerfilComponenteSerializer(relaciones, many=True)
            return Response(serializer.data)
        return Response({'error': 'perfil_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def por_componente(self, request):
        """Obtener perfiles de un componente específico"""
        componente_id = request.query_params.get('componente_id')
        if componente_id:
            relaciones = PerfilComponente.objects.filter(componente_id=componente_id)
            serializer = PerfilComponenteSerializer(relaciones, many=True)
            return Response(serializer.data)
        return Response({'error': 'componente_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class PerfilUsuarioViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo PerfilUsuario - REQUIERE AUTENTICACIÓN"""
    queryset = PerfilUsuario.objects.all()
    serializer_class = PerfilUsuarioSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def por_usuario(self, request):
        """Obtener perfiles de un usuario específico"""
        usuario_id = request.query_params.get('usuario_id')
        if usuario_id:
            relaciones = PerfilUsuario.objects.filter(usuario_id=usuario_id)
            serializer = PerfilUsuarioSerializer(relaciones, many=True)
            return Response(serializer.data)
        return Response({'error': 'usuario_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def por_perfil(self, request):
        """Obtener usuarios de un perfil específico"""
        perfil_id = request.query_params.get('perfil_id')
        if perfil_id:
            relaciones = PerfilUsuario.objects.filter(perfil_id=perfil_id)
            serializer = PerfilUsuarioSerializer(relaciones, many=True)
            return Response(serializer.data)
        return Response({'error': 'perfil_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
