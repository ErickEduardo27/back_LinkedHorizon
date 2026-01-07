from django.http import JsonResponse
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.filters import SearchFilter, OrderingFilter
from django.contrib.auth import authenticate
from django.db.models import Q
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView
import os
from django.conf import settings
from docxtpl import DocxTemplate
from .models import (
    Usuario, TipoCliente, Cliente, Consulta, SubConsulta, Componente, Perfil, PerfilComponente, PerfilUsuario,
    Priority, TicketStatus, Channel, Team, Agent, Category, SLAPolicy,
    Ticket, TicketParticipant, EventKind, TicketEvent, TicketComment,
    TicketAttachment, SatisfactionSurvey, ChatPlatform, ChatSession,
    ChatMessage, TicketSourceLink, Ubigeo, Local, Contrato, DocumentoContrato, PropuestaRenta,
    HistorialPropuesta, TagPropuesta, PropuestaTag, NotificacionPropuesta, bonificacion, Agencia
)
from .serializers import (
    UsuarioSerializer, UsuarioCreateSerializer, TipoClienteSerializer, ClienteSerializer, 
    ConsultaSerializer, SubConsultaSerializer, ComponenteSerializer, PerfilSerializer, 
    PerfilComponenteSerializer, PerfilUsuarioSerializer,
    UsuarioListSerializer, ClienteListSerializer, PerfilListSerializer,
    PrioritySerializer, TicketStatusSerializer, ChannelSerializer, EventKindSerializer, ChatPlatformSerializer,
    TeamSerializer, TeamListSerializer, AgentSerializer, AgentListSerializer,
    CategorySerializer, CategoryListSerializer, SLAPolicySerializer,
    TicketSerializer, TicketListSerializer, TicketCreateSerializer,
    TicketParticipantSerializer, TicketEventSerializer, TicketCommentSerializer,
    TicketAttachmentSerializer, SatisfactionSurveySerializer,
    ChatSessionSerializer, ChatMessageSerializer, TicketSourceLinkSerializer,
    ContratoWebhookSerializer, ContratoSerializer, ContratoCreateSerializer,
    UbigeoSerializer, LocalSerializer, LocalCreateSerializer, PropuestaRentaSerializer, PropuestaRentaCreateSerializer,
    PropuestaRentaListSerializer, HistorialPropuestaSerializer,
    TagPropuestaSerializer, PropuestaTagSerializer, NotificacionPropuestaSerializer, BonificacionSerializer,
    DocumentoContratoSerializer, AgenciaSerializer
)
import requests
from datetime import datetime
import re

import base64

from dateutil.relativedelta import relativedelta
from django.db import models


def _parse_component_order(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return float('inf')


# ==================== VISTAS DE AUTENTICACIÓN ====================

class RegisterView(APIView):
    """Vista para registro de usuarios"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = UsuarioCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, created = Token.objects.get_or_create(user=user)
            
            # Obtener perfiles y componentes del usuario (inicialmente vacíos)
            perfiles_con_componentes = user.get_perfiles_con_componentes()
            todos_los_componentes = user.get_componentes()
            componentes_ordenados = sorted(
                todos_los_componentes,
                key=lambda comp: _parse_component_order(getattr(comp, 'order', None))
            )
            
            return Response({
                'message': 'Usuario creado exitosamente',
                'token': token.key,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'nombre': user.nombre,
                    'email': user.email,
                    'estado': user.estado
                },
                'perfiles': perfiles_con_componentes,
                'componentes': [
                    {
                        'id': comp.id,
                        'nombre': comp.nombre,
                        'descripcion': comp.descripcion
                    } for comp in componentes_ordenados
                ]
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
            
            # Obtener perfiles y componentes del usuario
            perfiles_con_componentes = user.get_perfiles_con_componentes()
            todos_los_componentes = user.get_componentes()
            componentes_ordenados = sorted(
                todos_los_componentes,
                key=lambda comp: _parse_component_order(getattr(comp, 'order', None))
            )
            
            # Obtener el cliente asociado al usuario
            cliente = user.usuario.first() if hasattr(user, 'usuario') else None
            cliente_id = cliente.id if cliente else None
            
            return Response({
                'message': 'Login exitoso',
                'token': token.key,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'nombre': user.nombre,
                    'email': user.email,
                    'estado': user.estado,
                    'is_staff': user.is_staff,
                    'cliente_id': cliente_id
                },
                'perfiles': perfiles_con_componentes,
                'componentes': [
                    {
                        'id': comp.id,
                        'nombre': comp.nombre,
                        'descripcion': comp.descripcion,
                        'order': comp.order,
                        'seccion': comp.seccion
                    } for comp in componentes_ordenados
                ]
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
        
        # Obtener perfiles y componentes del usuario
        perfiles_con_componentes = request.user.get_perfiles_con_componentes()
        todos_los_componentes = request.user.get_componentes()
        componentes_ordenados = sorted(
            todos_los_componentes,
            key=lambda comp: _parse_component_order(getattr(comp, 'order', None))
        )
        
        response_data = serializer.data
        response_data['perfiles'] = perfiles_con_componentes
        response_data['componentes'] = [
            {
                'id': comp.id,
                'nombre': comp.nombre,
                'descripcion': comp.descripcion,
                'order': comp.order,
                'seccion': comp.seccion
            } for comp in componentes_ordenados
        ]
        
        return Response(response_data)
    
    def put(self, request):
        serializer = UsuarioSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': 'Perfil actualizado exitosamente',
                'user': serializer.data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class UserComponentsView(APIView):
    """Vista para obtener componentes del usuario autenticado"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Obtener componentes del usuario autenticado"""
        componentes = request.user.get_componentes()
        componentes_ordenados = sorted(
            componentes,
            key=lambda comp: _parse_component_order(getattr(comp, 'order', None))
        )
        return Response({
            'componentes': [
                {
                    'id': comp.id,
                    'nombre': comp.nombre,
                    'descripcion': comp.descripcion,
                    'order': comp.order,
                    'seccion': comp.seccion
                } for comp in componentes_ordenados
            ]
        })


class UserProfilesView(APIView):
    """Vista para obtener perfiles del usuario autenticado"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Obtener perfiles del usuario autenticado con sus componentes"""
        perfiles_con_componentes = request.user.get_perfiles_con_componentes()
        return Response({
            'perfiles': perfiles_con_componentes
        })


# ==================== VIEWSETS CON AUTENTICACIÓN ====================

class UsuarioViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Usuario - REQUIERE AUTENTICACIÓN"""
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return UsuarioListSerializer
        elif self.action == 'create':
            return UsuarioCreateSerializer  # 👈 Usa el serializer correcto al crear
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

    @action(detail=False, methods=['get'])
    def buscar_tipo(self, request):
        """Buscar usuarios por tipos de nombre de perfil"""
        nombre_perfil = request.query_params.get('nombre_perfil')
        if nombre_perfil:
            usuarios = Usuario.objects.filter(perfilusuario__perfil__nombre__icontains=nombre_perfil).distinct()
            serializer = UsuarioListSerializer(usuarios, many=True)
            return Response(serializer.data)
        return Response({'error': 'nombre_perfil es requerido'}, status=status.HTTP_400_BAD_REQUEST)


class TipoClienteViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo TipoCliente - REQUIERE AUTENTICACIÓN"""
    queryset = TipoCliente.objects.all()
    serializer_class = TipoClienteSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def activos(self, request):
        """Obtener tipos de cliente activos"""
        tipos = TipoCliente.objects.filter(estado=True)
        serializer = TipoClienteSerializer(tipos, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar tipos de cliente por nombre"""
        query = request.query_params.get('q', '')
        if query:
            tipos = TipoCliente.objects.filter(nombre__icontains=query)
        else:
            tipos = TipoCliente.objects.all()
        
        serializer = TipoClienteSerializer(tipos, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def clientes(self, request, pk=None):
        """Obtener clientes de un tipo específico"""
        tipo_cliente = self.get_object()
        clientes = tipo_cliente.clientes.all()
        serializer = ClienteSerializer(clientes, many=True)
        return Response(serializer.data)


class ClienteViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Cliente - REQUIERE AUTENTICACIÓN"""
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    
    @action(detail=False, methods=['get'])
    def buscar_por_dni(self, request):
        """Buscar cliente por DNI"""
        dni = request.query_params.get('dni')
        if not dni:
            return Response({'error': 'DNI es requerido'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            cliente = Cliente.objects.filter(
                Q(dni=dni) | Q(documento_identidad=dni)
            ).first()
            
            if cliente:
                serializer = ClienteSerializer(cliente)
                return Response({
                    'existe': True,
                    'cliente': serializer.data
                })
            else:
                return Response({
                    'existe': False
                })
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=False, methods=['get'])
    def datos_simulador(self, request):
        """Obtener datos del simulador para un cliente por DNI"""
        dni = request.query_params.get('dni')
        if not dni:
            return Response({'error': 'DNI es requerido'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # Buscar cliente por DNI o documento_identidad
            cliente = Cliente.objects.filter(
                Q(dni=dni) | Q(documento_identidad=dni)
            ).first()
            
            if not cliente:
                return Response({
                    'existe': False,
                    'mensaje': 'Cliente no encontrado'
                })
            
            # Buscar contratos relacionados con el cliente
            contratos = Contrato.objects.filter(
                Q(arrendador=cliente) | Q(arrendatario=cliente)
            ).select_related('local', 'arrendador', 'arrendatario')
            
            # Datos del cliente
            datos_cliente = {
                'id': cliente.id,
                'nombre': cliente.nombre,
                'dni': cliente.documento_principal,
                'direccion': cliente.direccion,
                'telefono': cliente.telefono,
                'email': cliente.email,
                'tipo_cliente': cliente.tipo_cliente,
                'tipo_persona': cliente.tipo_persona
            }
            
            # Obtener contratos activos (vigentes)
            contratos_activos = contratos.filter(estado='vigente')
            
            # Calcular datos agregados
            total_mensual = sum(
                float(contrato.monto_mensual or 0) 
                for contrato in contratos_activos
            )
            
            total_garantia = sum(
                float(contrato.monto_garantia or 0) 
                for contrato in contratos_activos
            )
            
            # Preparar respuesta
            response_data = {
                'existe': True,
                'cliente': datos_cliente,
                'resumen_contratos': {
                    'total_contratos': contratos.count(),
                    'contratos_activos': contratos_activos.count(),
                    'total_mensual': total_mensual,
                    'total_garantia': total_garantia
                },
                'contratos': [
                    {
                        'id': c.id,
                        'arrendador': c.arrendador.nombre,
                        'arrendatario': c.arrendatario.nombre,
                        'local': c.local.direccion if c.local else '',
                        'estado': c.estado,
                        'monto_mensual': float(c.monto_mensual or 0),
                        'monto_garantia': float(c.monto_garantia or 0),
                        'tipo_moneda': c.tipo_moneda,
                        'fecha_inicio': c.fecha_inicio.isoformat() if c.fecha_inicio else None,
                        'fecha_fin': c.fecha_fin.isoformat() if c.fecha_fin else None,
                        'plazo_meses': c.plazo_meses
                    }
                    for c in contratos[:10]  # Limitar a 10 contratos más recientes
                ]
            }
            
            return Response(response_data)
            
        except Exception as e:
            return Response({
                'error': 'Error al obtener datos del simulador',
                'mensaje': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return ClienteListSerializer
        return ClienteSerializer

    @action(detail=False, methods=['get'], permission_classes=[AllowAny])
    def buscar_por_dni(self, request):
        """Buscar cliente por DNI"""
        dni = request.query_params.get('dni')
        if not dni:
            return Response({'error': 'Debe enviar el parámetro dni'}, status=status.HTTP_400_BAD_REQUEST)
        
        cliente = Cliente.objects.filter(dni=dni).first()
        if cliente:
            serializer = ClienteSerializer(cliente)
            return Response({'existe': True, 'cliente': serializer.data})
        else:
            return Response({'existe': False, 'mensaje': 'Cliente no encontrado'})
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
    
    @action(detail=False, methods=['get'])
    def por_tipo(self, request):
        """Obtener clientes de un tipo específico"""
        tipo_cliente_id = request.query_params.get('tipo_cliente_id')
        if tipo_cliente_id:
            clientes = Cliente.objects.filter(tipo_cliente_id=tipo_cliente_id)
            serializer = ClienteListSerializer(clientes, many=True)
            return Response(serializer.data)
        return Response({'error': 'tipo_cliente_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)

class ConsultaViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Consulta - REQUIERE AUTENTICACIÓN"""
    queryset = Consulta.objects.all()
    serializer_class = ConsultaSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def activas(self, request):
        """Obtener consultas activas"""
        consultas = Consulta.objects.filter(estado=True)
        serializer = ConsultaSerializer(consultas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar consultas por nombre"""
        query = request.query_params.get('q', '')
        if query:
            consultas = Consulta.objects.filter(nombre__icontains=query)
        else:
            consultas = Consulta.objects.all()
        
        serializer = ConsultaSerializer(consultas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def por_tipo_cliente(self, request):
        """Obtener consultas de un tipo de cliente específico"""
        tipo_cliente_id = request.query_params.get('tipo_cliente_id')
        if tipo_cliente_id:
            consultas = Consulta.objects.filter(tipo_cliente_id=tipo_cliente_id)
            serializer = ConsultaSerializer(consultas, many=True)
            return Response(serializer.data)
        return Response({'error': 'tipo_cliente_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def subconsultas(self, request, pk=None):
        """Obtener subconsultas de una consulta específica"""
        consulta = self.get_object()
        subconsultas = consulta.subconsultas.all()
        serializer = SubConsultaSerializer(subconsultas, many=True)
        return Response(serializer.data)

class SubConsultaViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo SubConsulta - REQUIERE AUTENTICACIÓN"""
    queryset = SubConsulta.objects.all()
    serializer_class = SubConsultaSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def activas(self, request):
        """Obtener subconsultas activas"""
        subconsultas = SubConsulta.objects.filter(estado=True)
        serializer = SubConsultaSerializer(subconsultas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def buscar(self, request):
        """Buscar subconsultas por nombre"""
        query = request.query_params.get('q', '')
        if query:
            subconsultas = SubConsulta.objects.filter(nombre__icontains=query)
        else:
            subconsultas = SubConsulta.objects.all()
        
        serializer = SubConsultaSerializer(subconsultas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def por_consulta(self, request):
        """Obtener subconsultas de una consulta específica"""
        consulta_id = request.query_params.get('consulta_id')
        if consulta_id:
            subconsultas = SubConsulta.objects.filter(consulta_id=consulta_id)
            serializer = SubConsultaSerializer(subconsultas, many=True)
            return Response(serializer.data)
        return Response({'error': 'consulta_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)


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
    permission_classes = [AllowAny]
    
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


class UbigeoViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Ubigeo - REQUIERE AUTENTICACIÓN"""
    queryset = Ubigeo.objects.all()
    serializer_class = UbigeoSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None  # Desactivar paginación para devolver todos los ubigeos


class AgenciaViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Agencia - REQUIERE AUTENTICACIÓN"""
    queryset = Agencia.objects.all()
    serializer_class = AgenciaSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None  # Desactivar paginación para devolver todas las agencias


class LocalViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Local - REQUIERE AUTENTICACIÓN"""
    queryset = Local.objects.all()
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        """Usar LocalCreateSerializer para crear/actualizar, LocalSerializer para leer"""
        if self.action in ['create', 'update', 'partial_update']:
            return LocalCreateSerializer
        return LocalSerializer


class ContratoViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Contrato - REQUIERE AUTENTICACIÓN"""
    queryset = Contrato.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [SearchFilter, OrderingFilter]
    search_fields = [
        'nombre',
        'arrendatario__nombre',
        'arrendatario__documento_identidad',
        'arrendatario__dni',
        'arrendatario__ruc'
    ]
    ordering_fields = ['creado_en', 'nombre', 'fecha_inicio', 'fecha_fin']
    ordering = ['-creado_en']  # Orden por defecto
    
    def get_queryset(self):
        """Optimizar queryset con select_related para mejorar rendimiento"""
        return Contrato.objects.select_related('arrendador', 'arrendatario', 'local').all()
    
    def get_serializer_class(self):
        """Usar serializer diferente para crear vs leer"""
        if self.action == 'create':
            return ContratoCreateSerializer
        return ContratoSerializer
    
    @action(detail=False, methods=['get'])
    def por_arrendador(self, request):
        """Obtener contratos de un arrendador específico"""
        arrendador_id = request.query_params.get('arrendador_id')
        if arrendador_id:
            contratos = Contrato.objects.filter(arrendador_id=arrendador_id)
            serializer = ContratoSerializer(contratos, many=True)
            return Response(serializer.data)
        return Response({'error': 'arrendador_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def por_arrendatario(self, request):
        """Obtener contratos de un arrendatario específico"""
        arrendatario_id = request.query_params.get('arrendatario_id')
        if arrendatario_id:
            contratos = Contrato.objects.filter(arrendatario_id=arrendatario_id)
            serializer = ContratoSerializer(contratos, many=True)
            return Response(serializer.data)
        return Response({'error': 'arrendatario_id es requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def por_estado(self, request):
        """Obtener contratos por estado"""
        estado = request.query_params.get('estado')
        if estado:
            contratos = Contrato.objects.filter(estado=estado)
            serializer = ContratoSerializer(contratos, many=True)
            return Response(serializer.data)
        return Response({'error': 'estado es requerido'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['get'])
    def buscar_por_cliente(self, request):
        """Buscar contratos por DNI o RUC del arrendatario"""
        query = request.query_params.get('q')
        if not query:
            return Response({'error': 'Parámetro q (búsqueda) es requerido'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Buscar por DNI, RUC o nombre del arrendatario
        contratos = Contrato.objects.filter(
            Q(arrendatario__documento_identidad__icontains=query) |
            Q(arrendatario__ruc__icontains=query) |
            Q(arrendatario__nombre__icontains=query)
        )
        serializer = ContratoSerializer(contratos, many=True)
        return Response(serializer.data)


def consultar_dni(request):
    """
    Consulta el DNI en el API externo de RENIEC
    """
    numero_dni = request.GET.get('numero')
    if not numero_dni:
        return JsonResponse({'error': 'Número de DNI no proporcionado'}, status=400)

    try:
        # Llamada al API externo
        url = f"https://api.apis.net.pe/v2/reniec/dni?numero={numero_dni}"
        headers = {
            "Authorization": "Bearer apis-token-13227.EZwhdL4nu5JksFBEwIxSl3D49lVEmwtP",
            "Accept": "application/json"
        }
        response = requests.get(url, headers=headers)

        # Si el API externo responde
        if response.status_code == 200:
            return JsonResponse(response.json())
        else:
            return JsonResponse({'error': 'Error al consultar el API externo'}, status=response.status_code)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def extraer_numero_de_texto(texto):
    """Extrae números de un texto que puede contener texto adicional"""
    if not texto:
        return None
    # Buscar números, incluyendo decimales
    match = re.search(r'[\d,]+\.?\d*', texto.replace(',', ''))
    if match:
        try:
            return float(match.group().replace(',', ''))
        except:
            return None
    return None


def parsear_fecha(fecha_str):
    """Intenta parsear una fecha en formato español"""
    if not fecha_str or fecha_str.strip() == '':
        return None
    
    # Mapeo de meses en español
    meses = {
        'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4,
        'mayo': 5, 'junio': 6, 'julio': 7, 'agosto': 8,
        'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12
    }
    
    try:
        # Formato: "30 DE AGOSTO DE 2025"
        fecha_str = fecha_str.upper().strip()
        if 'DE' in fecha_str:
            partes = fecha_str.split('DE')
            if len(partes) == 3:
                dia = int(partes[0].strip())
                mes_nombre = partes[1].strip()
                año = int(partes[2].strip())
                mes = meses.get(mes_nombre, 1)
                return datetime(año, mes, dia).date()
    except:
        pass
    
    return None


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_contrato(request):
    try:
        # Validar que se haya enviado un archivo
        if 'archivo' not in request.FILES:
            return Response(
                {'error': 'No se envió archivo'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        archivo = request.FILES['archivo']
        
        # Validar tipo de archivo (PDF o Word)
        allowed_types = ['application/pdf', 'application/msword', 
                        'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
        if archivo.content_type not in allowed_types:
            return Response(
                {'error': 'Tipo de archivo no permitido. Solo PDF y Word.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validar tamaño (máximo 10MB)
        if archivo.size > 10 * 1024 * 1024:
            return Response(
                {'error': 'El archivo es demasiado grande. Máximo 10MB.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Obtener el nombre del contrato
        nombre_contrato = request.POST.get('nombre', '')
        if not nombre_contrato:
            return Response(
                {'error': 'El nombre del contrato es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Crear registro inicial del contrato con estado_carga='procesando'
        contrato = Contrato.objects.create(
            nombre=nombre_contrato,
            estado_carga='procesando',
            # Crear clientes dummy para cumplir con ForeignKey constraints
            arrendador=Cliente.objects.first() or Cliente.objects.create(
                nombre='Pendiente',
                tipo_cliente='arrendador',
                tipo_persona='juridica'
            ),
            arrendatario=Cliente.objects.first() or Cliente.objects.create(
                nombre='Pendiente',
                tipo_cliente='arrendatario',
                tipo_persona='juridica'
            ),
            local=Local.objects.first() or Local.objects.create(
                direccion='Pendiente',
                ubigeo=Ubigeo.objects.first() or Ubigeo.objects.create(
                    distrito='Pendiente',
                    provincia='Pendiente',
                    departamento='Pendiente'
                )
            )
        )
        
        # Preparar datos para enviar a la API externa
        files = {
            'archivo': (archivo.name, archivo.read(), archivo.content_type)
        }
        data = {
            'nombre': nombre_contrato,
            'contrato_id': contrato.id  # Enviar el ID del contrato creado
        }
        
        # Llamar a la API externa
        response = requests.post(

            'http://190.117.52.203:5173/webhook-test/contratos/upload',
            files=files,
            data=data,
            timeout=120  # Timeout de 30 segundos
        )
        
        # Validar respuesta de la API externa
        if response.status_code != 200:
            # Marcar el contrato como error si falla la API
            contrato.estado_carga = 'error'
            contrato.save()
            return Response(
                {'error': f'Error en la API externa: {response.status_code}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Agregar el contrato_id a la respuesta
        response_data = response.json()
        response_data['contrato_id'] = contrato.id
        return Response(response_data, status=status.HTTP_200_OK)
        
    except requests.exceptions.Timeout:
        return Response(
            {'error': 'Tiempo de espera agotado al conectar con la API externa'},
            status=status.HTTP_504_GATEWAY_TIMEOUT
        )
    except requests.exceptions.ConnectionError:
        return Response(
            {'error': 'Error al conectar con la API externa'},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )
    except requests.exceptions.RequestException as e:
        return Response(
            {'error': f'Error en la solicitud: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
    except Exception as e:
        return Response(
            {'error': f'Error inesperado: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(['POST'])
@permission_classes([AllowAny])  # Permitir acceso sin autenticación para webhooks
def procesar_contrato_webhook(request):
    try:
        # Validar datos recibidos
        serializer = ContratoWebhookSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'error': 'Datos inválidos',
                'detalles': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        # Obtener el ID del contrato desde los datos
        contrato_id = data.get('contrato_id')
        if not contrato_id:
            return Response({
                'error': 'contrato_id es requerido',
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Obtener el contrato existente
        try:
            contrato = Contrato.objects.get(id=contrato_id)
        except Contrato.DoesNotExist:
            return Response({
                'error': f'Contrato con ID {contrato_id} no encontrado'
            }, status=status.HTTP_404_NOT_FOUND)
        
        # 1. Crear o obtener Ubigeo
        ubigeo, _ = Ubigeo.objects.get_or_create(
            distrito=data['distrito'],
            provincia=data['provincia'],
            departamento=data['departamento'],
            defaults={
                'distrito': data['distrito'],
                'provincia': data['provincia'],
                'departamento': data['departamento']
            }
        )
        
        # 2. SOLO crear/obtener Cliente Arrendatario (NO arrendador)
        ruc_arrendatario_limpio = data.get('ruc_arrendatario', '').strip()
        arrendatario, _ = Cliente.objects.get_or_create(
            documento_identidad=ruc_arrendatario_limpio,
            defaults={
                'tipo_cliente': 'arrendatario',
                'tipo_persona': 'juridica',
                'nombre': data['arrendatario'],
                'documento_identidad': ruc_arrendatario_limpio,
                'ruc': ruc_arrendatario_limpio if ruc_arrendatario_limpio else None,
                'direccion': data.get('direccion_arrendatario', ''),
                'telefono': data.get('telefono_arrendatario', ''),
            }
        )
        
        # El arrendador se obtiene del contrato existente o se deja como está
        arrendador = contrato.arrendador
        
        # 3. Crear Local
        area_numero = extraer_numero_de_texto(data.get('area', ''))
        nro_pisos_numero = None
        if data.get('nro_pisos'):
            try:
                nro_pisos_numero = int(re.search(r'\d+', data['nro_pisos']).group())
            except:
                pass
        
        local = Local.objects.create(
            ubigeo=ubigeo,
            direccion=data['direccion_local'],
            area=area_numero,
            nro_pisos=nro_pisos_numero,
            uso=data.get('nro_pisos', '')
        )
        
        # 4. Parsear fechas
        # Intentar con fecha_inicio del JSON primero, sino con fecha_firma_contrato
        fecha_inicio = None
        if data.get('fecha_inicio'):
            fecha_inicio = parsear_fecha(data.get('fecha_inicio'))
        elif data.get('fecha_firma_contrato'):
            fecha_inicio = parsear_fecha(data.get('fecha_firma_contrato'))
        
        # Fecha fin: intentar parsearla del JSON, sino calcularla con plazo_meses
        fecha_fin = None
        if data.get('fecha_fin'):
            fecha_fin = parsear_fecha(data.get('fecha_fin'))
        elif fecha_inicio and data.get('plazo_meses'):
            # Extraer meses del plazo
            meses_match = re.search(r'\d+', data['plazo_meses'])
            if meses_match:
                meses = int(meses_match.group())
                fecha_fin = fecha_inicio + relativedelta(months=meses)
        
        # 5. Parsear montos
        monto_mensual = extraer_numero_de_texto(data.get('monto_mensual', ''))
        monto_garantia = extraer_numero_de_texto(data.get('monto_garantia', ''))
        monto_adelanto = extraer_numero_de_texto(data.get('monto_adelanto', ''))
        renta_mensual_actual = extraer_numero_de_texto(data.get('renta_mensual_actual', ''))
        renta_mensual_del_ultimo_periodo = extraer_numero_de_texto(data.get('renta_mensual_del_ultimo_periodo', ''))
        c_f = extraer_numero_de_texto(data.get('c_f', ''))
        alquiler_actual = extraer_numero_de_texto(data.get('alquiler_actual', ''))
        comision = extraer_numero_de_texto(data.get('comision', ''))
        
        # 6. Determinar tipo de moneda
        tipo_moneda = 'PEN'
        tipo_moneda_raw = data.get('tipo_moneda', '').upper()
        if tipo_moneda_raw in ['USD', 'DÓLARES', 'DOLLARS', 'US$']:
            tipo_moneda = 'USD'
        
        # 7. Parsear número de meses de adelanto
        nro_meses_adelanto = None
        if data.get('nro_meses_adelanto'):
            try:
                nro_meses_adelanto = int(re.search(r'\d+', data['nro_meses_adelanto']).group())
            except:
                pass
        
        # 8. Determinar si tiene impuesto a la renta
        con_impuesto_renta = False
        if data.get('con_impuesto_renta', '').lower() in ['si', 'sí', 'yes', 'true']:
            con_impuesto_renta = True
        
        # 9. Parsear plazo en meses
        plazo_meses = None
        if data.get('plazo_meses'):
            meses_match = re.search(r'\d+', data['plazo_meses'])
            if meses_match:
                plazo_meses = int(meses_match.group())
        
        # 10. Construir otros_detalles con cliente1 y cliente2 (SIN crearlos en BD)
        detalles = data.get('otros_detalles', '')
        
        clientes_info_list = []
        
        # Cliente 1: Guardar solo en texto, NO en BD
        if data.get('nombre_cliente1') and data.get('dni1'):
            clientes_info_list.append(
                f"Cliente 1: {data['nombre_cliente1']} (DNI: {data['dni1']})"
            )
        
        # Cliente 2: Guardar solo en texto, NO en BD
        if data.get('nombre_cliente2') and data.get('dni2'):
            clientes_info_list.append(
                f"Cliente 2: {data['nombre_cliente2']} (DNI: {data['dni2']})"
            )
        
        # Agregar información adicional
        detalles_adicionales = []
        
        if data.get('incremento_renta'):
            detalles_adicionales.append(f"Incremento de renta: {data['incremento_renta']}")
        
        if data.get('fecha_contrato'):
            detalles_adicionales.append(f"Fecha de contrato: {data['fecha_contrato']}")
        
        # Combinar todo en otros_detalles
        if clientes_info_list:
            if detalles:
                detalles = f"{detalles}\n\n--- Clientes Adicionales ---\n" + '\n'.join(clientes_info_list)
            else:
                detalles = "--- Clientes Adicionales ---\n" + '\n'.join(clientes_info_list)
        
        if detalles_adicionales:
            if detalles:
                detalles = f"{detalles}\n\n--- Información Adicional ---\n" + '\n'.join(detalles_adicionales)
            else:
                detalles = "--- Información Adicional ---\n" + '\n'.join(detalles_adicionales)
        
        # 11. ACTUALIZAR el Contrato existente con todos los datos
        contrato.arrendador = arrendador
        contrato.arrendatario = arrendatario
        contrato.local = local
        contrato.fecha_inicio = fecha_inicio
        contrato.fecha_fin = fecha_fin
        contrato.plazo_meses = plazo_meses
        contrato.tipo_moneda = tipo_moneda
        contrato.monto_mensual = monto_mensual
        contrato.monto_garantia = monto_garantia
        contrato.monto_adelanto = monto_adelanto
        contrato.nro_meses_adelanto = nro_meses_adelanto
        contrato.con_impuesto_renta = con_impuesto_renta
        contrato.porcentaje_impuesto_renta = data.get('porcentaje_impuesto_renta', '')
        contrato.renta_mensual_actual = renta_mensual_actual
        contrato.incremento_renta = data.get('incremento_renta', '')
        contrato.renta_mensual_del_ultimo_periodo = renta_mensual_del_ultimo_periodo
        # Nuevos campos
        contrato.agencia = data.get('agencia', '')
        contrato.c_f = c_f
        contrato.alquiler_actual = alquiler_actual
        contrato.reduccion_proyectada = data.get('reduccion_proyectada', '')
        contrato.comision = comision
        contrato.rebaja_a = data.get('rebaja_a', '')
        contrato.otros_detalles = detalles
        contrato.estado = 'vigente'
        
        # Mapear estado_carga recibido
        estado_carga_recibido = data.get('estado_carga', '').lower()
        if estado_carga_recibido in ['completado', 'completed', 'cargado', 'loaded']:
            contrato.estado_carga = 'cargado'
        else:
            contrato.estado_carga = 'cargado'  # Por defecto marcar como cargado
        
        contrato.save()
        
        return Response({
            'success': True,
            'message': 'Contrato actualizado exitosamente',
            'contrato_id': contrato.id,
            'arrendador': arrendador.nombre,
            'arrendatario': arrendatario.nombre,
            'local': local.direccion,
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        # Intentar marcar el contrato como error si es posible
        try:
            contrato_id = request.data.get('contrato_id')
            if contrato_id:
                contrato = Contrato.objects.get(id=contrato_id)
                contrato.estado_carga = 'error'
                contrato.save()
        except:
            pass
        
        return Response({
            'error': 'Error al procesar el contrato',
            'mensaje': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ---------------------------
# Propuestas de Renta
# ---------------------------

class PropuestaRentaViewSet(viewsets.ModelViewSet):
    """ViewSet para manejar propuestas de renta"""
    queryset = PropuestaRenta.objects.all()
    permission_classes = [IsAuthenticated]
    filterset_fields = ['contrato', 'estado', 'tipo_moneda']
    ordering_fields = ['creado_en', 'estado', 'ahorro_porcentaje']
    ordering = ['-creado_en']
    
    def get_serializer_class(self):
        """Seleccionar serializer según la acción"""
        if self.action == 'create':
            return PropuestaRentaCreateSerializer
        elif self.action == 'list':
            return PropuestaRentaListSerializer
        return PropuestaRentaSerializer
    
    def create(self, request, *args, **kwargs):
        """Crear una nueva propuesta de renta"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        propuesta = serializer.save()
        
        # Crear registro en historial
        HistorialPropuesta.objects.create(
            propuesta=propuesta,
            tipo_cambio='creacion',
            usuario=request.user,
            comentario='Propuesta de renta creada'
        )
        
        # Retornar datos completos
        output_serializer = PropuestaRentaSerializer(propuesta)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)
    
    @action(detail=True, methods=['post'])
    def aceptar(self, request, pk=None):
        """Aceptar una propuesta de renta y generar documentos"""
        from datetime import datetime
        from docx import Document
        from docx.shared import Pt, Inches, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        
        try:
            propuesta = self.get_object()
            if propuesta.estado == 'aceptada':
                return Response(
                    {'error': 'La propuesta ya fue aceptada'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            estado_anterior = propuesta.estado
            propuesta.estado = 'aceptada'
            
            # Generar URLs de documentos
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Crear registro en historial
            HistorialPropuesta.objects.create(
                propuesta=propuesta,
                tipo_cambio='aceptacion',
                estado_anterior=estado_anterior,
                estado_nuevo='aceptada',
                usuario=request.user,
                comentario=request.data.get('comentario', 'Propuesta aceptada')
            )
            
            # Crear notificación
            NotificacionPropuesta.objects.create(
                propuesta=propuesta,
                tipo='aceptada',
                titulo='Propuesta Aceptada',
                mensaje=f'La propuesta de renta para el contrato {propuesta.contrato.id} ha sido aceptada',
                usuario=request.user
            )

            # 🔧 Crear carpeta destino si no existe
            output_dir = os.path.join(settings.MEDIA_ROOT, "documentos")
            os.makedirs(output_dir, exist_ok=True)

            # 📄 GENERAR DOCUMENTO WORD usando plantilla
            # Obtener datos del contrato
            contrato = propuesta.contrato
            arrendatario = contrato.arrendatario
            arrendador = contrato.arrendador
            local = contrato.local
            
            # Obtener datos del ubigeo si existe
            ubigeo_info = {}
            if local.ubigeo:
                ubigeo_info = {
                    'distrito': local.ubigeo.distrito,
                    'provincia': local.ubigeo.provincia,
                    'departamento': local.ubigeo.departamento
                }
            
            # Formatear montos
            def formatear_monto(monto, moneda):
                """Formatea un monto con separadores de miles y decimales"""
                monto_str = f"{monto:,.2f}"
                # Separar parte entera y decimal
                partes = monto_str.split('.')
                parte_entera = partes[0].replace(',', '.')  # Separador de miles
                parte_decimal = partes[1] if len(partes) > 1 else '00'
                
                if moneda == 'USD':
                    return f"US$ {parte_entera},{parte_decimal}"
                else:
                    return f"S/ {parte_entera},{parte_decimal}"
            
            def numero_a_letras(numero):
                """Convierte un número a letras (versión mejorada)"""
                if numero == 0:
                    return "cero"
                
                unidades = ['', 'uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve']
                decenas = ['', 'diez', 'veinte', 'treinta', 'cuarenta', 'cincuenta', 'sesenta', 'setenta', 'ochenta', 'noventa']
                centenas = ['', 'ciento', 'doscientos', 'trescientos', 'cuatrocientos', 'quinientos', 
                           'seiscientos', 'setecientos', 'ochocientos', 'novecientos']
                
                especiales = {
                    10: 'diez', 11: 'once', 12: 'doce', 13: 'trece', 14: 'catorce', 15: 'quince',
                    16: 'dieciséis', 17: 'diecisiete', 18: 'dieciocho', 19: 'diecinueve',
                    20: 'veinte', 21: 'veintiuno', 22: 'veintidós', 23: 'veintitrés', 24: 'veinticuatro',
                    25: 'veinticinco', 26: 'veintiséis', 27: 'veintisiete', 28: 'veintiocho', 29: 'veintinueve'
                }
                
                if numero in especiales:
                    return especiales[numero]
                
                if numero < 10:
                    return unidades[numero]
                
                if numero < 100:
                    decena = numero // 10
                    unidad = numero % 10
                    if unidad == 0:
                        return decenas[decena]
                    else:
                        return f"{decenas[decena]} y {unidades[unidad]}"
                
                if numero < 1000:
                    centena = numero // 100
                    resto = numero % 100
                    if centena == 1 and resto == 0:
                        return "cien"
                    texto = centenas[centena]
                    if resto > 0:
                        return f"{texto} {numero_a_letras(resto)}"
                    return texto
                
                if numero < 1000000:
                    miles = numero // 1000
                    resto = numero % 1000
                    if miles == 1:
                        texto = "mil"
                    else:
                        texto = numero_a_letras(miles) + " mil"
                    
                    if resto > 0:
                        if resto < 100:
                            texto += f" {numero_a_letras(resto)}"
                        else:
                            texto += f" {numero_a_letras(resto)}"
                    return texto
                
                return str(numero)
            
            # Calcular fechas
            fecha_actual = datetime.now()
            fecha_contrato = contrato.fecha_inicio or fecha_actual.date()
            
            # Calcular meses de reducción (asumiendo que la reducción es temporal)
            # Por defecto, si no hay información específica, usar 6 meses
            meses_reduccion = 6
            fecha_inicio_reduccion = fecha_contrato.replace(month=1, day=1) if fecha_contrato.month > 6 else fecha_contrato.replace(year=fecha_contrato.year + 1, month=1, day=1)
            fecha_fin_reduccion = fecha_inicio_reduccion.replace(month=6, day=30)
            
            # Preparar contexto para la plantilla
            # Formatear mes en español
            meses_espanol = {
                1: 'enero', 2: 'febrero', 3: 'marzo', 4: 'abril', 5: 'mayo', 6: 'junio',
                7: 'julio', 8: 'agosto', 9: 'septiembre', 10: 'octubre', 11: 'noviembre', 12: 'diciembre'
            }
            
            context = {
                'ano': fecha_actual.year,
                'numero_addenda': '001',
                'fecha_contrato': fecha_contrato.strftime('%d de %B de %Y').replace(
                    fecha_contrato.strftime('%B'), meses_espanol[fecha_contrato.month]
                ),
                'fecha_addenda': fecha_actual.strftime('%d de %B de %Y').replace(
                    fecha_actual.strftime('%B'), meses_espanol[fecha_actual.month]
                ),
                'dia_addenda': fecha_actual.day,
                'dia_addenda_letras': numero_a_letras(fecha_actual.day),
                'mes_addenda': meses_espanol[fecha_actual.month],
                'ano_addenda': fecha_actual.year,
                
                # Datos del arrendatario
                'arrendatario_nombre': arrendatario.nombre or 'CAJA MUNICIPAL DE AHORRO Y CRÉDITO CUSCO S.A.',
                'arrendatario_ruc': arrendatario.ruc or arrendatario.documento_identidad or '20114839176',
                'arrendatario_partida': '11000484',
                'arrendatario_zona_registral': 'X - Sede Cusco',
                'arrendatario_representante1_nombre': 'JOHNNY ENRIQUE GASTAÑADUI VILLALVA',
                'arrendatario_representante1_dni': '18887464',
                'arrendatario_representante2_nombre': 'GUSTAVO ALONSO ESTEVES FLORES',
                'arrendatario_representante2_dni': '46354624',
                
                # Datos del arrendador
                'arrendador_nombre': arrendador.nombre or 'INVERSIONES ANA FLAVIA E.I.R.L.',
                'arrendador_ruc': arrendador.ruc or arrendador.documento_identidad or '20531657617',
                'arrendador_domicilio': arrendador.direccion or 'Calle Berlín N° 363, Dpto. 901, distrito de Miraflores, provincia y departamento de Lima',
                'arrendador_representante_nombre': 'EVELYN LIDIA NORIEGA APONTE',
                'arrendador_representante_dni': '32981956',
                'arrendador_representante_cargo': 'Gerente',
                
                # Datos del local
                'local_direccion': local.direccion or 'Jr. Francisco Bolognesi N° 562-566-570',
                'local_distrito': ubigeo_info.get('distrito', 'Chimbote'),
                'local_provincia': ubigeo_info.get('provincia', 'Santa'),
                'local_departamento': ubigeo_info.get('departamento', 'Áncash'),
                'local_partida': '07002277',
                'local_oficina_registral': 'Oficina Registral de Chimbote',
                
                # Datos de renta
                'renta_mensual_original': formatear_monto(float(propuesta.renta_mensual_actual or 0), propuesta.tipo_moneda),
                'renta_mensual_original_numero': float(propuesta.renta_mensual_actual or 0),
                'renta_mensual_original_letras': numero_a_letras(int(propuesta.renta_mensual_actual or 0)),
                'renta_mensual_propuesta': formatear_monto(float(propuesta.renta_mensual_propuesta or 0), propuesta.tipo_moneda),
                'renta_mensual_propuesta_numero': float(propuesta.renta_mensual_propuesta or 0),
                'renta_mensual_propuesta_letras': numero_a_letras(int(propuesta.renta_mensual_propuesta or 0)),
                'tipo_moneda': propuesta.tipo_moneda,
                
                # Fechas de reducción
                'fecha_inicio_reduccion': fecha_inicio_reduccion.strftime('%d de %B de %Y').replace(
                    fecha_inicio_reduccion.strftime('%B'), meses_espanol[fecha_inicio_reduccion.month]
                ),
                'mes_inicio_reduccion': meses_espanol[fecha_inicio_reduccion.month],
                'ano_inicio_reduccion': fecha_inicio_reduccion.year,
                'fecha_fin_reduccion': fecha_fin_reduccion.strftime('%d de %B de %Y').replace(
                    fecha_fin_reduccion.strftime('%B'), meses_espanol[fecha_fin_reduccion.month]
                ),
                'mes_fin_reduccion': meses_espanol[fecha_fin_reduccion.month],
                'ano_fin_reduccion': fecha_fin_reduccion.year,
            }
            
            # Cargar plantilla
            template_path = os.path.join(settings.BASE_DIR, 'supra', 'templates', 'plantilla_adenda.docx')
            doc = DocxTemplate(template_path)
            
            # Renderizar plantilla con el contexto
            doc.render(context)
            
            # Guardar documento
            nombre_archivo = f"Adenda_Propuesta_{propuesta.id}_{timestamp}.docx"
            ruta_archivo = os.path.join(output_dir, nombre_archivo)
            doc.save(ruta_archivo)
            
            # Generar URL pública
            url_publica = f"{settings.MEDIA_URL}documentos/{nombre_archivo}"
            
            # Guardar el estado de la propuesta
            propuesta.save()
            
            # Crear registro en DocumentoContrato
            documento_adenda = DocumentoContrato.objects.create(
                contrato=propuesta.contrato,
                tipo_documento='adenda',
                ruta_archivo=f'documentos/{nombre_archivo}',
                url_contrato=url_publica,
                url_cronograma=""
            )
            
            # Respuesta final con toda la información
            response_data = PropuestaRentaSerializer(propuesta).data
            response_data['documentos_generados'] = {
                'documento_word': url_publica,
                'archivo': nombre_archivo,
                'mensaje': '✅ Propuesta aceptada. Documento generado exitosamente'
            }
            response_data['documento_id'] = documento_adenda.id
            
            return Response(response_data)
            
        except Exception as e:
            print(f"❌ Error en aceptar propuesta: {str(e)}")
            import traceback
            traceback.print_exc()
            return Response(
                {'error': f'Error al procesar propuesta: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=True, methods=['post'])
    def aceptarRenovacion(self, request, pk=None):
        """Aceptar una renovacion de renta y generar documentos"""
        from datetime import datetime
        from docx import Document
        from docx.shared import Pt, Inches, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
        
        try:
            propuesta = self.get_object()
            if propuesta.estado == 'aceptada':
                return Response(
                    {'error': 'La renovación ya fue aceptada'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            estado_anterior = propuesta.estado
            propuesta.estado = 'aceptada'
            
            # Generar URLs de documentos
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Crear registro en historial
            HistorialPropuesta.objects.create(
                propuesta=propuesta,
                tipo_cambio='aceptacion',
                estado_anterior=estado_anterior,
                estado_nuevo='aceptada',
                usuario=request.user,
                comentario=request.data.get('comentario', 'Renovación aceptada')
            )
            
            # Crear notificación
            NotificacionPropuesta.objects.create(
                propuesta=propuesta,
                tipo='aceptada',
                titulo='Propuesta Aceptada',
                mensaje=f'La propuesta de renta para el contrato {propuesta.contrato.id} ha sido aceptada',
                usuario=request.user
            )

            # 🔧 Crear carpeta destino si no existe
            output_dir = os.path.join(settings.MEDIA_ROOT, "documentos")
            os.makedirs(output_dir, exist_ok=True)

            # 📄 GENERAR DOCUMENTO WORD usando plantilla
            # Obtener datos del contrato
            contrato = propuesta.contrato
            arrendatario = contrato.arrendatario
            arrendador = contrato.arrendador
            local = contrato.local
            
            # Obtener datos del ubigeo si existe
            ubigeo_info = {}
            if local.ubigeo:
                ubigeo_info = {
                    'distrito': local.ubigeo.distrito,
                    'provincia': local.ubigeo.provincia,
                    'departamento': local.ubigeo.departamento
                }
            
            # Formatear montos
            def formatear_monto(monto, moneda):
                """Formatea un monto con separadores de miles y decimales"""
                monto_str = f"{monto:,.2f}"
                # Separar parte entera y decimal
                partes = monto_str.split('.')
                parte_entera = partes[0].replace(',', '.')  # Separador de miles
                parte_decimal = partes[1] if len(partes) > 1 else '00'
                
                if moneda == 'USD':
                    return f"US$ {parte_entera},{parte_decimal}"
                else:
                    return f"S/ {parte_entera},{parte_decimal}"
            
            def numero_a_letras(numero):
                """Convierte un número a letras (versión mejorada)"""
                if numero == 0:
                    return "cero"
                
                unidades = ['', 'uno', 'dos', 'tres', 'cuatro', 'cinco', 'seis', 'siete', 'ocho', 'nueve']
                decenas = ['', 'diez', 'veinte', 'treinta', 'cuarenta', 'cincuenta', 'sesenta', 'setenta', 'ochenta', 'noventa']
                centenas = ['', 'ciento', 'doscientos', 'trescientos', 'cuatrocientos', 'quinientos', 
                           'seiscientos', 'setecientos', 'ochocientos', 'novecientos']
                
                especiales = {
                    10: 'diez', 11: 'once', 12: 'doce', 13: 'trece', 14: 'catorce', 15: 'quince',
                    16: 'dieciséis', 17: 'diecisiete', 18: 'dieciocho', 19: 'diecinueve',
                    20: 'veinte', 21: 'veintiuno', 22: 'veintidós', 23: 'veintitrés', 24: 'veinticuatro',
                    25: 'veinticinco', 26: 'veintiséis', 27: 'veintisiete', 28: 'veintiocho', 29: 'veintinueve'
                }
                
                if numero in especiales:
                    return especiales[numero]
                
                if numero < 10:
                    return unidades[numero]
                
                if numero < 100:
                    decena = numero // 10
                    unidad = numero % 10
                    if unidad == 0:
                        return decenas[decena]
                    else:
                        return f"{decenas[decena]} y {unidades[unidad]}"
                
                if numero < 1000:
                    centena = numero // 100
                    resto = numero % 100
                    if centena == 1 and resto == 0:
                        return "cien"
                    texto = centenas[centena]
                    if resto > 0:
                        return f"{texto} {numero_a_letras(resto)}"
                    return texto
                
                if numero < 1000000:
                    miles = numero // 1000
                    resto = numero % 1000
                    if miles == 1:
                        texto = "mil"
                    else:
                        texto = numero_a_letras(miles) + " mil"
                    
                    if resto > 0:
                        if resto < 100:
                            texto += f" {numero_a_letras(resto)}"
                        else:
                            texto += f" {numero_a_letras(resto)}"
                    return texto
                
                return str(numero)
            
            # Calcular fechas
            fecha_actual = datetime.now()
            fecha_contrato = contrato.fecha_inicio or fecha_actual.date()
            
            # Calcular meses de reducción (asumiendo que la reducción es temporal)
            # Por defecto, si no hay información específica, usar 6 meses
            meses_reduccion = 6
            fecha_inicio_reduccion = fecha_contrato.replace(month=1, day=1) if fecha_contrato.month > 6 else fecha_contrato.replace(year=fecha_contrato.year + 1, month=1, day=1)
            fecha_fin_reduccion = fecha_inicio_reduccion.replace(month=6, day=30)
            
            # Preparar contexto para la plantilla
            # Formatear mes en español
            meses_espanol = {
                1: 'enero', 2: 'febrero', 3: 'marzo', 4: 'abril', 5: 'mayo', 6: 'junio',
                7: 'julio', 8: 'agosto', 9: 'septiembre', 10: 'octubre', 11: 'noviembre', 12: 'diciembre'
            }
            
            context = {
                'ano': fecha_actual.year,
                'numero_addenda': '001',
                'fecha_contrato': fecha_contrato.strftime('%d de %B de %Y').replace(
                    fecha_contrato.strftime('%B'), meses_espanol[fecha_contrato.month]
                ),
                'fecha_addenda': fecha_actual.strftime('%d de %B de %Y').replace(
                    fecha_actual.strftime('%B'), meses_espanol[fecha_actual.month]
                ),
                'dia_addenda': fecha_actual.day,
                'dia_addenda_letras': numero_a_letras(fecha_actual.day),
                'mes_addenda': meses_espanol[fecha_actual.month],
                'ano_addenda': fecha_actual.year,
                
                # Datos del arrendatario
                'arrendatario_nombre': arrendatario.nombre or 'CAJA MUNICIPAL DE AHORRO Y CRÉDITO CUSCO S.A.',
                'arrendatario_ruc': arrendatario.ruc or arrendatario.documento_identidad or '20114839176',
                'arrendatario_partida': '11000484',
                'arrendatario_zona_registral': 'X - Sede Cusco',
                'arrendatario_representante1_nombre': 'JOHNNY ENRIQUE GASTAÑADUI VILLALVA',
                'arrendatario_representante1_dni': '18887464',
                'arrendatario_representante2_nombre': 'GUSTAVO ALONSO ESTEVES FLORES',
                'arrendatario_representante2_dni': '46354624',
                
                # Datos del arrendador
                'arrendador_nombre': arrendador.nombre or 'INVERSIONES ANA FLAVIA E.I.R.L.',
                'arrendador_ruc': arrendador.ruc or arrendador.documento_identidad or '20531657617',
                'arrendador_domicilio': arrendador.direccion or 'Calle Berlín N° 363, Dpto. 901, distrito de Miraflores, provincia y departamento de Lima',
                'arrendador_representante_nombre': 'EVELYN LIDIA NORIEGA APONTE',
                'arrendador_representante_dni': '32981956',
                'arrendador_representante_cargo': 'Gerente',
                
                # Datos del local
                'local_direccion': local.direccion or 'Jr. Francisco Bolognesi N° 562-566-570',
                'local_distrito': ubigeo_info.get('distrito', 'Chimbote'),
                'local_provincia': ubigeo_info.get('provincia', 'Santa'),
                'local_departamento': ubigeo_info.get('departamento', 'Áncash'),
                'local_partida': '07002277',
                'local_oficina_registral': 'Oficina Registral de Chimbote',
                
                # Datos de renta
                'renta_mensual_original': formatear_monto(float(propuesta.renta_mensual_actual or 0), propuesta.tipo_moneda),
                'renta_mensual_original_numero': float(propuesta.renta_mensual_actual or 0),
                'renta_mensual_original_letras': numero_a_letras(int(propuesta.renta_mensual_actual or 0)),
                'renta_mensual_propuesta': formatear_monto(float(propuesta.renta_mensual_propuesta or 0), propuesta.tipo_moneda),
                'renta_mensual_propuesta_numero': float(propuesta.renta_mensual_propuesta or 0),
                'renta_mensual_propuesta_letras': numero_a_letras(int(propuesta.renta_mensual_propuesta or 0)),
                'tipo_moneda': propuesta.tipo_moneda,
                
                # Fechas de reducción
                'fecha_inicio_reduccion': fecha_inicio_reduccion.strftime('%d de %B de %Y').replace(
                    fecha_inicio_reduccion.strftime('%B'), meses_espanol[fecha_inicio_reduccion.month]
                ),
                'mes_inicio_reduccion': meses_espanol[fecha_inicio_reduccion.month],
                'ano_inicio_reduccion': fecha_inicio_reduccion.year,
                'fecha_fin_reduccion': fecha_fin_reduccion.strftime('%d de %B de %Y').replace(
                    fecha_fin_reduccion.strftime('%B'), meses_espanol[fecha_fin_reduccion.month]
                ),
                'mes_fin_reduccion': meses_espanol[fecha_fin_reduccion.month],
                'ano_fin_reduccion': fecha_fin_reduccion.year,
            }
            
            # Cargar plantilla
            template_path = os.path.join(settings.BASE_DIR, 'supra', 'templates', 'plantilla_adenda.docx')
            doc = DocxTemplate(template_path)
            
            # Renderizar plantilla con el contexto
            doc.render(context)
            
            # Guardar documento
            nombre_archivo = f"Adenda_Propuesta_{propuesta.id}_{timestamp}.docx"
            ruta_archivo = os.path.join(output_dir, nombre_archivo)
            doc.save(ruta_archivo)
            
            # Generar URL pública
            url_publica = f"{settings.MEDIA_URL}documentos/{nombre_archivo}"
            
            # Guardar el estado de la propuesta
            propuesta.save()
            
            # Crear registro en DocumentoContrato
            documento_adenda = DocumentoContrato.objects.create(
                contrato=propuesta.contrato,
                tipo_documento='renovacion',
                ruta_archivo=f'documentos/{nombre_archivo}',
                url_contrato=url_publica,
                url_cronograma=""
            )
            
            # Respuesta final con toda la información
            response_data = PropuestaRentaSerializer(propuesta).data
            response_data['documentos_generados'] = {
                'documento_word': url_publica,
                'archivo': nombre_archivo,
                'mensaje': '✅ Propuesta aceptada. Documento generado exitosamente'
            }
            response_data['documento_id'] = documento_adenda.id
            
            return Response(response_data)
            
        except Exception as e:
            print(f"❌ Error en aceptar propuesta: {str(e)}")
            import traceback
            traceback.print_exc()
            return Response(
                {'error': f'Error al procesar propuesta: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'])
    def rechazar(self, request, pk=None):
        """Rechazar una propuesta de renta"""
        propuesta = self.get_object()
        
        if propuesta.estado == 'rechazada':
            return Response(
                {'error': 'La propuesta ya fue rechazada'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        estado_anterior = propuesta.estado
        propuesta.estado = 'rechazada'
        propuesta.save()
        
        # Crear registro en historial
        HistorialPropuesta.objects.create(
            propuesta=propuesta,
            tipo_cambio='rechazo',
            estado_anterior=estado_anterior,
            estado_nuevo='rechazada',
            usuario=request.user,
            comentario=request.data.get('comentario', 'Propuesta rechazada')
        )
        
        # Crear notificación
        NotificacionPropuesta.objects.create(
            propuesta=propuesta,
            tipo='rechazada',
            titulo='Propuesta Rechazada',
            mensaje=f'La propuesta de renta para el contrato {propuesta.contrato.id} ha sido rechazada',
            usuario=request.user
        )
        
        serializer = PropuestaRentaSerializer(propuesta)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cancelar(self, request, pk=None):
        """Cancelar una propuesta de renta"""
        propuesta = self.get_object()
        
        if propuesta.estado == 'cancelada':
            return Response(
                {'error': 'La propuesta ya fue cancelada'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        estado_anterior = propuesta.estado
        propuesta.estado = 'cancelada'
        propuesta.save()
        
        # Crear registro en historial
        HistorialPropuesta.objects.create(
            propuesta=propuesta,
            tipo_cambio='estado',
            estado_anterior=estado_anterior,
            estado_nuevo='cancelada',
            usuario=request.user,
            comentario=request.data.get('comentario', 'Propuesta cancelada')
        )
        
        serializer = PropuestaRentaSerializer(propuesta)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def historial(self, request, pk=None):
        """Obtener historial de cambios de una propuesta"""
        propuesta = self.get_object()
        historial = propuesta.historial.all()
        serializer = HistorialPropuestaSerializer(historial, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def estadisticas(self, request):
        """Obtener estadísticas de propuestas"""
        total_propuestas = PropuestaRenta.objects.count()
        propuestas_aceptadas = PropuestaRenta.objects.filter(estado='aceptada').count()
        propuestas_rechazadas = PropuestaRenta.objects.filter(estado='rechazada').count()
        propuestas_pendientes = PropuestaRenta.objects.filter(estado='propuesta').count()
        
        # Ahorro total
        ahorro_total = PropuestaRenta.objects.filter(
            estado='aceptada'
        ).aggregate(
            total=models.Sum(models.F('total_original') - models.F('total_propuesta'))
        )['total'] or 0
        
        # Comisión total
        comision_total = PropuestaRenta.objects.filter(
            estado='aceptada'
        ).aggregate(
            total=models.Sum('comision_negociador')
        )['total'] or 0
        
        return Response({
            'total_propuestas': total_propuestas,
            'propuestas_aceptadas': propuestas_aceptadas,
            'propuestas_rechazadas': propuestas_rechazadas,
            'propuestas_pendientes': propuestas_pendientes,
            'ahorro_total': float(ahorro_total),
            'comision_total': float(comision_total)
        })
    
    @action(detail=True, methods=['get'])
    def generar_documento(self, request, pk=None):
        """Generar documento (Word o PDF) para una propuesta"""
        propuesta = self.get_object()
        formato = request.query_params.get('formato', 'pdf').lower()
        
        if formato not in ['pdf', 'word']:
            return Response(
                {'error': 'Formato inválido. Use "pdf" o "word"'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Aquí se implementaría la lógica de generación de documentos
            # Por ahora, retornamos información sobre el documento
            documento_info = {
                'propuesta_id': propuesta.id,
                'formato': formato,
                'contrato_id': propuesta.contrato.id,
                'renta_mensual_actual': float(propuesta.renta_mensual_actual or 0),
                'renta_mensual_propuesta': float(propuesta.renta_mensual_propuesta or 0),
                'ahorro_porcentaje_proyectado': float(propuesta.ahorro_porcentaje_proyectado or 0),
                'comision_negociador': float(propuesta.comision_negociador),
                'tipo_moneda': propuesta.tipo_moneda,
                'mensaje': f'Documento {formato.upper()} generado exitosamente'
            }
            return Response(documento_info)
        except Exception as e:
            return Response(
                {'error': f'Error generando documento: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['get'])
    def cronograma_pagos(self, request, pk=None):
        """Obtener cronograma de pagos para una propuesta"""
        propuesta = self.get_object()
        
        try:
            cronograma = []
            renta = propuesta.renta_mensual_propuesta or propuesta.renta_mensual_actual
            plazo = propuesta.plazo_meses_reduccion
            fecha_inicio = propuesta.contrato.fecha_inicio
            
            # Generar cronograma mes a mes
            fecha_actual = fecha_inicio
            acumulado = 0
            
            for mes in range(1, plazo + 1):
                acumulado += renta
                cronograma.append({
                    'mes': mes,
                    'fecha': fecha_actual.isoformat(),
                    'renta_mensual': float(renta),
                    'total_acumulado': float(acumulado),
                    'pagado': False
                })
                # Avanzar al próximo mes
                if fecha_actual.month == 12:
                    fecha_actual = fecha_actual.replace(year=fecha_actual.year + 1, month=1)
                else:
                    fecha_actual = fecha_actual.replace(month=fecha_actual.month + 1)
            
            return Response({
                'propuesta_id': propuesta.id,
                'total_meses': plazo,
                'renta_mensual': float(renta),
                'total_propuesta': float(propuesta.total_propuesta or 0),
                'cronograma': cronograma
            })
        except Exception as e:
            return Response(
                {'error': f'Error generando cronograma: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'])
    def agregar_tag(self, request, pk=None):
        """Agregar tag a una propuesta"""
        propuesta = self.get_object()
        tag_id = request.data.get('tag_id')
        
        if not tag_id:
            return Response(
                {'error': 'tag_id es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            tag = TagPropuesta.objects.get(id=tag_id)
        except TagPropuesta.DoesNotExist:
            return Response(
                {'error': 'Tag no encontrado'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        propuesta_tag, created = PropuestaTag.objects.get_or_create(
            propuesta=propuesta,
            tag=tag
        )
        
        serializer = PropuestaTagSerializer(propuesta_tag)
        status_code = status.HTTP_201_CREATED if created else status.HTTP_200_OK
        return Response(serializer.data, status=status_code)
    
    @action(detail=True, methods=['post'])
    def remover_tag(self, request, pk=None):
        """Remover tag de una propuesta"""
        propuesta = self.get_object()
        tag_id = request.data.get('tag_id')
        
        if not tag_id:
            return Response(
                {'error': 'tag_id es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            PropuestaTag.objects.get(propuesta=propuesta, tag_id=tag_id).delete()
            return Response({'mensaje': 'Tag removido exitosamente'})
        except PropuestaTag.DoesNotExist:
            return Response(
                {'error': 'Tag no encontrado en esta propuesta'},
                status=status.HTTP_404_NOT_FOUND
            )


# ---------------------------
# ViewSets para Tags y Historial
# ---------------------------

class TagPropuestaViewSet(viewsets.ModelViewSet):
    """ViewSet para gestionar Tags de Propuestas"""
    queryset = TagPropuesta.objects.filter(activo=True)
    serializer_class = TagPropuestaSerializer
    permission_classes = [IsAuthenticated]


class NotificacionPropuestaViewSet(viewsets.ModelViewSet):
    """ViewSet para gestionar Notificaciones de Propuestas"""
    queryset = NotificacionPropuesta.objects.all()
    serializer_class = NotificacionPropuestaSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Obtener notificaciones del usuario actual"""
        return NotificacionPropuesta.objects.filter(usuario=self.request.user)
    
    @action(detail=True, methods=['post'])
    def marcar_como_leido(self, request, pk=None):
        """Marcar notificación como leída"""
        notificacion = self.get_object()
        notificacion.leido = True
        notificacion.save()
        return Response({'mensaje': 'Notificación marcada como leída'})


# ---------------------------
# ViewSet para Bonificaciones
# ---------------------------

class BonificacionViewSet(viewsets.ModelViewSet):
    """ViewSet para gestionar Bonificaciones"""
    queryset = bonificacion.objects.all()
    serializer_class = BonificacionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Obtener bonificaciones activas o todas según el parámetro"""
        queryset = bonificacion.objects.all()
        estado = self.request.query_params.get('estado')
        
        if estado is not None:
            # Si es 'true' o '1', filtrar solo activas
            if estado.lower() in ['true', '1', 'activas']:
                queryset = queryset.filter(estado=True)
            # Si es 'false' o '0', filtrar solo inactivas
            elif estado.lower() in ['false', '0', 'inactivas']:
                queryset = queryset.filter(estado=False)
        
        return queryset.order_by('-creado_en')
    
    @action(detail=True, methods=['post'])
    def activar(self, request, pk=None):
        """Activar una bonificación"""
        bonif = self.get_object()
        bonif.estado = True
        bonif.save()
        serializer = self.get_serializer(bonif)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def desactivar(self, request, pk=None):
        """Desactivar una bonificación"""
        bonif = self.get_object()
        bonif.estado = False
        bonif.save()
        serializer = self.get_serializer(bonif)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def activas(self, request):
        """Obtener solo bonificaciones activas"""
        queryset = self.get_queryset().filter(estado=True)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def inactivas(self, request):
        """Obtener solo bonificaciones inactivas"""
        queryset = self.get_queryset().filter(estado=False)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


# ---------------------------
# ViewSet para Documentos de Contrato
# ---------------------------

class DocumentoContratoViewSet(viewsets.ModelViewSet):
    """ViewSet para gestionar Documentos de Contratos"""
    queryset = DocumentoContrato.objects.all()
    serializer_class = DocumentoContratoSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['contrato', 'tipo_documento']
    ordering_fields = ['fecha_subida', 'tipo_documento']
    ordering = ['-fecha_subida']
    
    def get_queryset(self):
        """Obtener documentos con filtros opcionales"""
        # Optimizar con select_related para evitar consultas N+1
        queryset = DocumentoContrato.objects.select_related(
            'contrato', 'contrato__arrendador', 'contrato__arrendatario'
        ).all()
        
        # Filtro por contrato
        contrato_id = self.request.query_params.get('contrato')
        if contrato_id:
            queryset = queryset.filter(contrato_id=contrato_id)
        
        # Filtro por tipo de documento
        tipo_documento = self.request.query_params.get('tipo_documento')
        if tipo_documento:
            queryset = queryset.filter(tipo_documento=tipo_documento)
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def por_contrato(self, request):
        """Obtener documentos de un contrato específico"""
        contrato_id = request.query_params.get('contrato_id')
        
        if not contrato_id:
            return Response(
                {'error': 'contrato_id es requerido'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            documentos = DocumentoContrato.objects.filter(contrato_id=contrato_id)
            serializer = self.get_serializer(documentos, many=True)
            return Response(serializer.data)
        except DocumentoContrato.DoesNotExist:
            return Response(
                {'error': 'No hay documentos para este contrato'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['get'])
    def adendas(self, request):
        """Obtener solo adendas"""
        queryset = DocumentoContrato.objects.filter(tipo_documento='adenda')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def contratos_firmados(self, request):
        """Obtener solo contratos firmados"""
        queryset = DocumentoContrato.objects.filter(tipo_documento='contrato_firmado')
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)