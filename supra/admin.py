from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, MapaFigura


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    """Admin para el modelo Usuario"""
    list_display = ('email', 'nombre', 'estado', 'is_staff', 'creado_en')
    list_filter = ('estado', 'is_staff', 'is_superuser', 'creado_en')
    search_fields = ('email', 'nombre', 'username')
    ordering = ('email',)
    
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Información Personal', {'fields': ('nombre', 'email')}),
        ('Permisos', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Fechas Importantes', {'fields': ('last_login', 'date_joined', 'creado_en')}),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'nombre', 'password1', 'password2'),
        }),
    )


@admin.register(MapaFigura)
class MapaFiguraAdmin(admin.ModelAdmin):
    """Admin para el modelo MapaFigura"""
    list_display = ('nombre', 'tipo', 'color', 'activo', 'creado_en')
    list_filter = ('tipo', 'activo', 'creado_en')
    search_fields = ('nombre', 'descripcion')
    ordering = ('-creado_en',)
    readonly_fields = ('id', 'creado_en', 'actualizado_en')
    fieldsets = (
        ('Información Principal', {
            'fields': ('nombre', 'tipo', 'color', 'activo')
        }),
        ('Coordenadas', {
            'fields': ('coordenadas',)
        }),
        ('Descripción', {
            'fields': ('descripcion',)
        }),
        ('Auditoría', {
            'fields': ('id', 'creado_en', 'actualizado_en'),
            'classes': ('collapse',)
        }),
    )
