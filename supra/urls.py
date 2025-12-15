from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UsuarioViewSet, TipoClienteViewSet, ClienteViewSet, ConsultaViewSet, SubConsultaViewSet,
    ComponenteViewSet, PerfilViewSet, PerfilComponenteViewSet, PerfilUsuarioViewSet,
    UbigeoViewSet, LocalViewSet, ContratoViewSet, AgenciaViewSet,
    RegisterView, LoginView, LogoutView, UserProfileView,
    UserComponentsView, UserProfilesView, consultar_dni, procesar_contrato_webhook, upload_contrato,
    PropuestaRentaViewSet, TagPropuestaViewSet, NotificacionPropuestaViewSet, BonificacionViewSet,
    DocumentoContratoViewSet
)
from .ticket_views import (
    PriorityViewSet, TicketStatusViewSet, ChannelViewSet, EventKindViewSet, ChatPlatformViewSet,
    TeamViewSet, AgentViewSet, CategoryViewSet, SLAPolicyViewSet,
    TicketViewSet, TicketParticipantViewSet, TicketEventViewSet, TicketCommentViewSet,
    TicketAttachmentViewSet, SatisfactionSurveyViewSet,
    ChatSessionViewSet, ChatMessageViewSet, TicketSourceLinkViewSet, HistorialTicketStatusViewSet
)
from .dashboard_views import get_dashboard_tickets_totals_mes
from django.conf import settings
from django.conf.urls.static import static
# Create router and register viewsets
router = DefaultRouter()

# Viewsets originales (usuarios, perfiles, componentes)
router.register(r'usuarios', UsuarioViewSet)
router.register(r'tipos-cliente', TipoClienteViewSet)
router.register(r'clientes', ClienteViewSet)
router.register(r'consultas', ConsultaViewSet)
router.register(r'subconsultas', SubConsultaViewSet)
router.register(r'componentes', ComponenteViewSet)
router.register(r'perfiles', PerfilViewSet)
router.register(r'perfil-componentes', PerfilComponenteViewSet)
router.register(r'perfil-usuarios', PerfilUsuarioViewSet)

# Viewsets para contratos
router.register(r'ubigeos', UbigeoViewSet)
router.register(r'locales', LocalViewSet)
router.register(r'contratos', ContratoViewSet)
router.register(r'agencias', AgenciaViewSet)

# Viewsets para propuestas de renta
router.register(r'propuestas-renta', PropuestaRentaViewSet)
router.register(r'tags-propuesta', TagPropuestaViewSet)
router.register(r'notificaciones-propuesta', NotificacionPropuestaViewSet)

# Viewsets para bonificaciones
router.register(r'bonificaciones', BonificacionViewSet)

# Viewsets para documentos de contrato
router.register(r'documentos-contrato', DocumentoContratoViewSet)

# Viewsets para catálogos
router.register(r'prioridades', PriorityViewSet)
router.register(r'estados-ticket', TicketStatusViewSet)
router.register(r'canales', ChannelViewSet)
router.register(r'tipos-evento', EventKindViewSet)
router.register(r'plataformas-chat', ChatPlatformViewSet)

# Viewsets para equipos y agentes
router.register(r'equipos', TeamViewSet)
router.register(r'agentes', AgentViewSet)

# Viewsets para categorías y SLA
router.register(r'categorias', CategoryViewSet)
router.register(r'politicas-sla', SLAPolicyViewSet)

# Viewsets para tickets
router.register(r'tickets', TicketViewSet)
router.register(r'participantes-ticket', TicketParticipantViewSet)
router.register(r'eventos-ticket', TicketEventViewSet)
router.register(r'comentarios-ticket', TicketCommentViewSet)
router.register(r'adjuntos-ticket', TicketAttachmentViewSet)
router.register(r'encuestas-satisfaccion', SatisfactionSurveyViewSet)

# Viewsets para chat
router.register(r'sesiones-chat', ChatSessionViewSet)
router.register(r'mensajes-chat', ChatMessageViewSet)
router.register(r'vinculos-ticket-origen', TicketSourceLinkViewSet)

# Viewsets para historial
router.register(r'historial-ticket-status', HistorialTicketStatusViewSet)

urlpatterns = [
    # Endpoints de autenticación (sin autenticación requerida)
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    
    # Endpoints que requieren autenticación
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/profile/', UserProfileView.as_view(), name='user-profile'),
    path('auth/my-components/', UserComponentsView.as_view(), name='user-components'),
    path('auth/my-profiles/', UserProfilesView.as_view(), name='user-profiles'),
    path('api/consultar-dni/', consultar_dni, name='consultar_dni'),
    # Webhook endpoint para contratos (sin autenticación)
    path('webhook-test/contratos/upload/', procesar_contrato_webhook, name='webhook-contratos-upload'),
    # Endpoint de carga de contratos (llama a la API externa)
    path('api/contratos/upload/', upload_contrato, name='contratos-upload'),
    # API endpoints (requieren autenticación)
    path('api/', include(router.urls)),
    path('api/dashboard/tickets-totals-mes/', get_dashboard_tickets_totals_mes, name='dashboard-tickets-totals-mes'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)