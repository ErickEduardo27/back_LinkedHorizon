from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UsuarioViewSet, ClienteViewSet, ComponenteViewSet, 
    PerfilViewSet, PerfilComponenteViewSet, PerfilUsuarioViewSet
)

# Create router and register viewsets
router = DefaultRouter()
router.register(r'usuarios', UsuarioViewSet)
router.register(r'clientes', ClienteViewSet)
router.register(r'componentes', ComponenteViewSet)
router.register(r'perfiles', PerfilViewSet)
router.register(r'perfil-componentes', PerfilComponenteViewSet)
router.register(r'perfil-usuarios', PerfilUsuarioViewSet)

urlpatterns = [
    path('api/', include(router.urls)),
]
