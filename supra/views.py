from django.http import JsonResponse
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import authenticate
from django.db.models import Q
from rest_framework.authtoken.models import Token
from rest_framework.views import APIView
from .models import (
    Usuario, TipoCliente, Cliente, Consulta, SubConsulta, Componente, Perfil, PerfilComponente, PerfilUsuario,
    Priority, TicketStatus, Channel, Team, Agent, Category, SLAPolicy,
    Ticket, TicketParticipant, EventKind, TicketEvent, TicketComment,
    TicketAttachment, SatisfactionSurvey, ChatPlatform, ChatSession,
    ChatMessage, TicketSourceLink, Ubigeo, Local, Contrato, DocumentoContrato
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
    UbigeoSerializer, LocalSerializer
)
import requests
from datetime import datetime
import re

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
                    } for comp in todos_los_componentes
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
                        'descripcion': comp.descripcion
                    } for comp in todos_los_componentes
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
        
        response_data = serializer.data
        response_data['perfiles'] = perfiles_con_componentes
        response_data['componentes'] = [
            {
                'id': comp.id,
                'nombre': comp.nombre,
                'descripcion': comp.descripcion
            } for comp in todos_los_componentes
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
        return Response({
            'componentes': [
                {
                    'id': comp.id,
                    'nombre': comp.nombre,
                    'descripcion': comp.descripcion
                } for comp in componentes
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


class LocalViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Local - REQUIERE AUTENTICACIÓN"""
    queryset = Local.objects.all()
    serializer_class = LocalSerializer
    permission_classes = [IsAuthenticated]


class ContratoViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Contrato - REQUIERE AUTENTICACIÓN"""
    queryset = Contrato.objects.all()
    permission_classes = [IsAuthenticated]
    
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
    """
    Endpoint para cargar archivos de contratos.
    El backend se encarga de enviar el archivo a la API externa.
    """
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
        
        # Preparar datos para enviar a la API externa
        files = {'archivo': archivo}
        data = {
            'nombre': request.POST.get('nombre', ''),
            'cliente_id': request.POST.get('cliente_id', ''),
            'tipo': request.POST.get('tipo', ''),
            'fecha_inicio': request.POST.get('fecha_inicio', ''),
            'fecha_fin': request.POST.get('fecha_fin', ''),
            'descripcion': request.POST.get('descripcion', ''),
        }
        
        # Llamar a la API externa
        response = requests.post(
            'http://190.117.52.203:6379/webhook-test/contratos/upload',
            files=files,
            data=data,
            timeout=30  # Timeout de 30 segundos
        )
        
        # Validar respuesta de la API externa
        if response.status_code != 200:
            return Response(
                {'error': f'Error en la API externa: {response.status_code}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        return Response(response.json(), status=status.HTTP_200_OK)
        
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
    """
    Webhook endpoint para recibir y procesar datos de contratos
    """
    try:
        # Validar datos recibidos
        serializer = ContratoWebhookSerializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                'error': 'Datos inválidos',
                'detalles': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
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
        
        # 2. Crear o obtener Cliente Arrendador
        ruc_arrendador_limpio = data.get('ruc_arrendador', '').strip()
        arrendador, _ = Cliente.objects.get_or_create(
            documento_identidad=ruc_arrendador_limpio,
            defaults={
                'tipo_cliente': 'arrendador',
                'tipo_persona': 'juridica',
                'nombre': data['arrendador'],
                'documento_identidad': ruc_arrendador_limpio,
                'ruc': ruc_arrendador_limpio if ruc_arrendador_limpio else None,
                'direccion': data.get('direccion_arrendador', ''),
                'telefono': data.get('telefono_arrendador', ''),
            }
        )
        
        # 3. Crear o obtener Cliente Arrendatario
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
        
        # 4. Crear Local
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
            uso=data.get('nro_pisos', '')  # Usar el campo nro_pisos como uso temporal
        )
        
        # 5. Parsear fechas y montos
        fecha_inicio = parsear_fecha(data.get('fecha_firma_contrato', ''))
        fecha_fin = None
        if fecha_inicio and data.get('plazo_meses'):
            # Extraer meses del plazo
            meses_match = re.search(r'\d+', data['plazo_meses'])
            if meses_match:
                meses = int(meses_match.group())
                from dateutil.relativedelta import relativedelta
                fecha_fin = fecha_inicio + relativedelta(months=meses)
        
        # Parsear montos
        monto_mensual = extraer_numero_de_texto(data.get('monto_mensual', ''))
        monto_garantia = extraer_numero_de_texto(data.get('monto_garantia', ''))
        
        # Determinar tipo de moneda
        tipo_moneda = 'PEN'
        if data.get('tipo_moneda', '').upper() in ['USD', 'DÓLARES', 'DOLLARS']:
            tipo_moneda = 'USD'
        
        # Parsear número de meses de adelanto
        nro_meses_adelanto = None
        if data.get('nro_meses_adelanto'):
            try:
                nro_meses_adelanto = int(re.search(r'\d+', data['nro_meses_adelanto']).group())
            except:
                pass
        
        # Determinar si tiene impuesto a la renta
        con_impuesto_renta = False
        if data.get('con_impuesto_renta', '').lower() in ['si', 'sí', 'yes', 'true']:
            con_impuesto_renta = True
        
        # Parsear plazo en meses
        plazo_meses = None
        if data.get('plazo_meses'):
            meses_match = re.search(r'\d+', data['plazo_meses'])
            if meses_match:
                plazo_meses = int(meses_match.group())
        
        # 6. Registrar clientes adicionales (si existen)
        clientes_adicionales = []
        
        # Cliente 1
        if data.get('nombre_cliente1') and data.get('dni1'):
            cliente1, _ = Cliente.objects.get_or_create(
                documento_identidad=data['dni1'],
                defaults={
                    'tipo_cliente': 'arrendatario',
                    'tipo_persona': 'natural',
                    'nombre': data['nombre_cliente1'],
                    'documento_identidad': data['dni1'],
                    'direccion': data.get('direccion_arrendatario', ''),
                    'telefono': data.get('telefono_arrendatario', ''),
                }
            )
            clientes_adicionales.append(cliente1)
        
        # Cliente 2
        if data.get('nombre_cliente2') and data.get('dni2'):
            cliente2, _ = Cliente.objects.get_or_create(
                documento_identidad=data['dni2'],
                defaults={
                    'tipo_cliente': 'arrendatario',
                    'tipo_persona': 'natural',
                    'nombre': data['nombre_cliente2'],
                    'documento_identidad': data['dni2'],
                    'direccion': data.get('direccion_arrendatario', ''),
                    'telefono': data.get('telefono_arrendatario', ''),
                }
            )
            clientes_adicionales.append(cliente2)
        
        # Si hay clientes adicionales, agregarlos al campo "otros_detalles"
        detalles = data.get('otros_detalles', '')
        if clientes_adicionales:
            clientes_info = 'Clientes adicionales: ' + ', '.join([f"{c.nombre} (DNI: {c.documento_principal})" for c in clientes_adicionales])
            if detalles:
                detalles = f"{detalles}\n\n{clientes_info}"
            else:
                detalles = clientes_info
        
        # 7. Crear Contrato
        contrato = Contrato.objects.create(
            arrendador=arrendador,
            arrendatario=arrendatario,
            local=local,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            plazo_meses=plazo_meses,
            tipo_moneda=tipo_moneda,
            monto_mensual=monto_mensual,
            monto_garantia=monto_garantia,
            nro_meses_adelanto=nro_meses_adelanto,
            con_impuesto_renta=con_impuesto_renta,
            porcentaje_impuesto_renta=data.get('porcentaje_impuesto_renta', ''),
            otros_detalles=detalles,  # Usar detalles actualizados con info de clientes adicionales
            estado='vigente'
        )
        
        return Response({
            'success': True,
            'message': 'Contrato procesado exitosamente',
            'contrato_id': contrato.id,
            'arrendador': arrendador.nombre,
            'arrendatario': arrendatario.nombre,
            'local': local.direccion,
            'clientes_adicionales': [
                {
                    'id': c.id,
                    'nombre': c.nombre,
                    'dni': c.documento_principal
                } for c in clientes_adicionales
            ]
        }, status=status.HTTP_201_CREATED)
        
    except Exception as e:
        return Response({
            'error': 'Error al procesar el contrato',
            'mensaje': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)