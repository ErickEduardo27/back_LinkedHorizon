from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, Cliente, Componente, Perfil, PerfilComponente, PerfilUsuario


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


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    """Admin para el modelo Cliente"""
    list_display = ('nombre', 'ruc', 'email', 'telefono', 'creado_en')
    list_filter = ('creado_en',)
    search_fields = ('nombre', 'ruc', 'email', 'telefono')
    ordering = ('nombre',)
    readonly_fields = ('creado_en',)


@admin.register(Componente)
class ComponenteAdmin(admin.ModelAdmin):
    """Admin para el modelo Componente"""
    list_display = ('nombre', 'descripcion')
    search_fields = ('nombre', 'descripcion')
    ordering = ('nombre',)


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    """Admin para el modelo Perfil"""
    list_display = ('nombre', 'descripcion')
    search_fields = ('nombre', 'descripcion')
    ordering = ('nombre',)


@admin.register(PerfilComponente)
class PerfilComponenteAdmin(admin.ModelAdmin):
    """Admin para el modelo PerfilComponente"""
    list_display = ('perfil', 'componente')
    list_filter = ('perfil', 'componente')
    search_fields = ('perfil__nombre', 'componente__nombre')
    ordering = ('perfil', 'componente')


@admin.register(PerfilUsuario)
class PerfilUsuarioAdmin(admin.ModelAdmin):
    """Admin para el modelo PerfilUsuario"""
    list_display = ('usuario', 'perfil', 'usuario_email')
    list_filter = ('perfil',)
    search_fields = ('usuario__nombre', 'usuario__email', 'perfil__nombre')
    ordering = ('usuario', 'perfil')
    
    def usuario_email(self, obj):
        return obj.usuario.email
    usuario_email.short_description = 'Email del Usuario'
