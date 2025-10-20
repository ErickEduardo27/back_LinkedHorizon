from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Usuario, TipoCliente, Cliente, Consulta, SubConsulta, Componente, Perfil, PerfilComponente, PerfilUsuario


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


@admin.register(TipoCliente)
class TipoClienteAdmin(admin.ModelAdmin):
    """Admin para el modelo TipoCliente"""
    list_display = ('nombre', 'descripcion', 'estado', 'creado_en')
    list_filter = ('estado', 'creado_en')
    search_fields = ('nombre', 'descripcion')
    ordering = ('nombre',)
    readonly_fields = ('creado_en',)


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    """Admin para el modelo Cliente"""
    list_display = ('nombre', 'tipo_cliente', 'dni', 'email', 'telefono', 'creado_en')
    list_filter = ('tipo_cliente', 'creado_en')
    search_fields = ('nombre', 'dni', 'email', 'telefono')
    ordering = ('nombre',)
    readonly_fields = ('creado_en',)


@admin.register(Consulta)
class ConsultaAdmin(admin.ModelAdmin):
    """Admin para el modelo Consulta"""
    list_display = ('nombre', 'tipo_cliente', 'descripcion', 'estado', 'creado_en')
    list_filter = ('tipo_cliente', 'estado', 'creado_en')
    search_fields = ('nombre', 'descripcion')
    ordering = ('nombre',)
    readonly_fields = ('creado_en',)


@admin.register(SubConsulta)
class SubConsultaAdmin(admin.ModelAdmin):
    """Admin para el modelo SubConsulta"""
    list_display = ('nombre', 'consulta', 'descripcion', 'estado', 'creado_en')
    list_filter = ('consulta', 'estado', 'creado_en')
    search_fields = ('nombre', 'descripcion', 'consulta__nombre')
    ordering = ('consulta', 'nombre')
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
