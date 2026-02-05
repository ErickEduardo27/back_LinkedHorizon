from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    UsuarioViewSet, MapaFiguraViewSet,
    RegisterView, LoginView, LogoutView, UserProfileView
)
from django.conf import settings
from django.conf.urls.static import static

# Create router and register viewsets
router = DefaultRouter()

# Viewsets
router.register(r'usuarios', UsuarioViewSet)
router.register(r'figuras-mapa', MapaFiguraViewSet)

urlpatterns = [
    # Endpoints de autenticación (sin autenticación requerida)
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    
    # Endpoints que requieren autenticación
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/profile/', UserProfileView.as_view(), name='user-profile'),
    
    # API endpoints (requieren autenticación)
    path('api/', include(router.urls)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
