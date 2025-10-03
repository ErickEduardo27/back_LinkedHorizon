from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import authenticate
from django.db.models import Q
from .models import Usuario, Cliente, Componente, Perfil, PerfilComponente, PerfilUsuario
from .serializers import (
    UsuarioSerializer, ClienteSerializer, ComponenteSerializer, 
    PerfilSerializer, PerfilComponenteSerializer, PerfilUsuarioSerializer,
    UsuarioListSerializer, ClienteListSerializer, PerfilListSerializer
)


class UsuarioViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Usuario"""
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
    """ViewSet para el modelo Cliente"""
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
    """ViewSet para el modelo Componente"""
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
    """ViewSet para el modelo Perfil"""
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
    """ViewSet para el modelo PerfilComponente"""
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
    """ViewSet para el modelo PerfilUsuario"""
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
    
    @action(detail=True, methods=['post'])
    def asignar_usuario(self, request, pk=None):
        """Asignar un usuario a un perfil"""
        perfil_usuario = self.get_object()
        usuario_id = request.data.get('usuario_id')
        
        if not usuario_id:
            return Response(
                {'error': 'usuario_id es requerido'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            usuario = Usuario.objects.get(id=usuario_id)
            PerfilUsuario.objects.create(perfil=perfil_usuario.perfil, usuario=usuario)
            return Response({'message': 'Usuario asignado correctamente'})
        except Usuario.DoesNotExist:
            return Response(
                {'error': 'Usuario no encontrado'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {'error': str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )
