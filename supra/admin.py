from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    Usuario, TipoCliente, Cliente, Consulta, SubConsulta, Componente, Perfil, PerfilComponente, PerfilUsuario,
    Ubigeo, Local, Contrato, DocumentoContrato
)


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


@admin.register(Ubigeo)
class UbigeoAdmin(admin.ModelAdmin):
    """Admin para el modelo Ubigeo"""
    list_display = ('distrito', 'provincia', 'departamento')
    list_filter = ('provincia', 'departamento')
    search_fields = ('distrito', 'provincia', 'departamento')
    ordering = ('departamento', 'provincia', 'distrito')


@admin.register(Local)
class LocalAdmin(admin.ModelAdmin):
    """Admin para el modelo Local"""
    list_display = ('direccion', 'ubigeo', 'area', 'nro_pisos', 'uso')
    list_filter = ('ubigeo__provincia', 'ubigeo__departamento', 'uso')
    search_fields = ('direccion', 'uso')
    ordering = ('direccion',)
    readonly_fields = ('id',)


@admin.register(Contrato)
class ContratoAdmin(admin.ModelAdmin):
    """Admin para el modelo Contrato"""
    list_display = ('id', 'arrendador', 'arrendatario', 'local', 'estado', 'monto_mensual', 'tipo_moneda', 'creado_en')
    list_filter = ('estado', 'tipo_moneda', 'con_impuesto_renta', 'creado_en')
    search_fields = ('arrendador__nombre', 'arrendatario__nombre', 'local__direccion')
    ordering = ('-creado_en',)
    readonly_fields = ('id', 'creado_en',)
    fieldsets = (
        ('Información Principal', {
            'fields': ('arrendador', 'arrendatario', 'local', 'estado')
        }),
        ('Fechas y Plazos', {
            'fields': ('fecha_inicio', 'fecha_fin', 'plazo_meses')
        }),
        ('Información Económica', {
            'fields': ('tipo_moneda', 'monto_mensual', 'monto_garantia', 'nro_meses_adelanto')
        }),
        ('Impuesto a la Renta', {
            'fields': ('con_impuesto_renta', 'porcentaje_impuesto_renta')
        }),
        ('Detalles Adicionales', {
            'fields': ('otros_detalles',)
        }),
        ('Auditoría', {
            'fields': ('id', 'creado_en'),
            'classes': ('collapse',)
        }),
    )


@admin.register(DocumentoContrato)
class DocumentoContratoAdmin(admin.ModelAdmin):
    """Admin para el modelo DocumentoContrato"""
    list_display = ('contrato', 'tipo_documento', 'fecha_subida', 'nombre_archivo')
    list_filter = ('tipo_documento', 'fecha_subida')
    search_fields = ('contrato__id', 'contrato__arrendador__nombre', 'contrato__arrendatario__nombre')
    ordering = ('-fecha_subida',)
    readonly_fields = ('id', 'fecha_subida',)
    
    def nombre_archivo(self, obj):
        return obj.nombre_archivo
    nombre_archivo.short_description = 'Archivo'
