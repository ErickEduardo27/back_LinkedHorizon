from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver
from datetime import timedelta
import uuid
import shortuuid


class Usuario(AbstractUser):
    """Tabla de usuarios del sistema"""
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    email = models.EmailField(unique=True, verbose_name="Email")
    estado = models.BooleanField(default=True, verbose_name="Estado Activo")
    creado_en = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Creación")
    
    # Usar email como campo de autenticación principal
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'nombre']
    
    class Meta:
        db_table = 'usuario'
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering = ['email']
    
    def __str__(self):
        return f"{self.nombre} ({self.email})"


class TipoCliente(models.Model):
    """Tabla de tipos de clientes (Empresa, Persona Natural, Gobierno, etc.)"""
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    estado = models.BooleanField(default=True, verbose_name="Estado Activo")
    creado_en = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Creación")
    
    class Meta:
        db_table = 'tipo_cliente'
        verbose_name = 'Tipo de Cliente'
        verbose_name_plural = 'Tipos de Clientes'
    
    def __str__(self):
        return self.nombre


class Cliente(models.Model):
    """Tabla de clientes (arrendador o arrendatario)"""
    TIPO_CLIENTE_CHOICES = [
        ('arrendador', 'Arrendador'),
        ('arrendatario', 'Arrendatario'),
    ]
    
    TIPO_PERSONA_CHOICES = [
        ('natural', 'Persona Natural'),
        ('juridica', 'Persona Jurídica'),
    ]
    
    tipo_cliente = models.CharField(
        max_length=20,
        choices=TIPO_CLIENTE_CHOICES,
        blank=True,
        null=True,
        verbose_name="Tipo de Cliente"
    )
    tipo_persona = models.CharField(
        max_length=20,
        choices=TIPO_PERSONA_CHOICES,
        blank=True,
        null=True,
        verbose_name="Tipo de Persona"
    )
    nombre = models.CharField(max_length=150, verbose_name="Nombre")
    documento_identidad = models.CharField(
        max_length=12,
        blank=True,
        null=True,
        verbose_name="Documento de Identidad"
    )
    ruc = models.CharField(
        max_length=11,
        blank=True,
        null=True,
        verbose_name="RUC"
    )
    direccion = models.TextField(blank=True, null=True, verbose_name="Dirección")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")
    
    # Campos legacy para compatibilidad
    tipo_cliente_legacy = models.ForeignKey(
        'TipoCliente', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='clientes_legacy',
        verbose_name="Tipo de Cliente (Legacy)"
    )
    usuario = models.ForeignKey(
        'Usuario', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='cliente_usuario',
        verbose_name="Usuario"
    )
    dni = models.CharField(max_length=12, blank=True, null=True, verbose_name="DNI (Legacy)")
    creado_en = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Creación")
    
    class Meta:
        db_table = 'cliente'
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        constraints = [
            models.CheckConstraint(
                check=models.Q(tipo_cliente__in=['arrendador', 'arrendatario']) | models.Q(tipo_cliente__isnull=True),
                name='cliente_tipo_cliente_check'
            ),
            models.CheckConstraint(
                check=models.Q(tipo_persona__in=['natural', 'juridica']) | models.Q(tipo_persona__isnull=True),
                name='cliente_tipo_persona_check'
            ),
        ]
    
    def __str__(self):
        return self.nombre
    
    @property
    def documento_principal(self):
        """Retorna el documento principal según el tipo de persona"""
        if self.tipo_persona == 'juridica':
            return self.ruc or self.documento_identidad
        return self.documento_identidad or self.dni


class Ubigeo(models.Model):
    """Tabla de ubigeos (distrito, provincia, departamento)"""
    distrito = models.CharField(max_length=150, verbose_name="Distrito")
    provincia = models.CharField(max_length=150, verbose_name="Provincia")
    departamento = models.CharField(max_length=150, verbose_name="Departamento")
    
    class Meta:
        db_table = 'ubigeo'
        verbose_name = 'Ubigeo'
        verbose_name_plural = 'Ubigeos'
        ordering = ['departamento', 'provincia', 'distrito']
    
    def __str__(self):
        return f"{self.distrito}, {self.provincia}, {self.departamento}"


class Local(models.Model):
    """Tabla de locales/inmuebles"""
    ubigeo = models.ForeignKey(
        Ubigeo,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='locales',
        verbose_name="Ubigeo"
    )
    area = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Área (m²)"
    )
    nro_pisos = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="Número de Pisos"
    )
    uso = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Uso"
    )
    direccion = models.TextField(verbose_name="Dirección")
    
    class Meta:
        db_table = 'local'
        verbose_name = 'Local'
        verbose_name_plural = 'Locales'
    
    def __str__(self):
        return f"Local - {self.direccion}"


class Agencia(models.Model):
    """Tabla de agencias con ubicación y coordenadas"""
    nombre_agencia = models.CharField(
        max_length=150,
        verbose_name="Agencia"
    )
    direccion = models.TextField(
        verbose_name="Dirección"
    )
    fecha = models.DateField(
        verbose_name="Fecha",
        null=True,
        blank=True
    )
    coordenada = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        verbose_name="Coordenada",
        help_text="Coordenadas geográficas (latitud, longitud)"
    )
    creado_en = models.DateTimeField(
        default=timezone.now,
        verbose_name="Fecha de Creación"
    )
    
    class Meta:
        db_table = 'agencia'
        verbose_name = 'Agencia'
        verbose_name_plural = 'Agencias'
        ordering = ['-creado_en']
    
    def __str__(self):
        return f"{self.nombre_agencia} - {self.direccion}"


class Contrato(models.Model):
    """Tabla de contratos de arrendamiento"""
    ESTADO_CHOICES = [
        ('vigente', 'Vigente'),
        ('vencido', 'Vencido'),
        ('renovar', 'Renovar'),
        ('renegociar', 'Renegociar'),
        ('cancelado', 'Cancelado'),
    ]
    
    TIPO_MONEDA_CHOICES = [
        ('PEN', 'Soles (PEN)'),
        ('USD', 'Dólares (USD)'),
    ]
    ESTADO_CARGA_CHOICES = [
        ('procesando', 'Procesando'),
        ('cargado', 'Cargado'),
        ('error', 'Error'),
    ]
    
    nombre = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Nombre del Contrato"
    )
    
    arrendador = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name='contratos_como_arrendador',
        verbose_name="Arrendador"
    )
    arrendatario = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name='contratos_como_arrendatario',
        verbose_name="Arrendatario"
    )
    local = models.ForeignKey(
        Local,
        on_delete=models.PROTECT,
        related_name='contratos',
        verbose_name="Local"
    )
    fecha_inicio = models.DateField(verbose_name="Fecha de Inicio", null=True, blank=True)
    fecha_fin = models.DateField(verbose_name="Fecha de Fin", null=True, blank=True)
    plazo_meses = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="Plazo (meses)"
    )
    tipo_moneda = models.CharField(
        max_length=3,
        choices=TIPO_MONEDA_CHOICES,
        default='PEN',
        verbose_name="Tipo de Moneda"
    )
    renta_mensual_inicial = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name="Renta Mensual Inicial"
    )
    cada_incrementa_mes = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name="Cada Incrementa Mes"
    )
    procentaje_incremento = models.CharField(
            max_length=50,
            blank=True,
            null=True,
            verbose_name="Procentaje Incremento"
        )
    inicio_incremento_mes = models.CharField(
            max_length=50,
            blank=True,
            null=True,
            verbose_name="Inicio Incremento Mes"
        )
    fin_incremento_mes = models.CharField(
            max_length=50,
            blank=True,
            null=True,
            verbose_name="Fin Incremento Mes"
        )
    mesesGracia = models.CharField(
            max_length=50,
            blank=True,
            null=True,
            verbose_name="Meses Gracia"
        )
    monto_mensual = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Monto Mensual"
    )
    monto_garantia = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Monto de Garantía"
    )
    nro_meses_adelanto = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="Número de Meses Adelanto"
    )
    con_impuesto_renta = models.BooleanField(
        default=False,
        verbose_name="Con Impuesto a la Renta"
    )
    porcentaje_impuesto_renta = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name="Porcentaje Impuesto Renta"
    )
    monto_adelanto = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Monto de Adelanto"
    )
    renta_mensual_actual = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Renta Mensual Actual"
    )
    incremento_renta = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Incremento de Renta"
    )
    
    otros_detalles = models.TextField(
        blank=True,
        null=True,
        verbose_name="Otros Detalles"
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='vigente',
        verbose_name="Estado"
    )
    estado_carga = models.CharField(
        max_length=20,
        choices=ESTADO_CARGA_CHOICES,
        default='vigente',
        verbose_name="Estado"
    )
    creado_en = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Creación")
    

    # 🔧 Ajustes recomendados
    inicio_incremento_mes = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="Mes de inicio del incremento"
    )

    fin_incremento_mes = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="Mes de fin del incremento (si aplica)"
    )

    porcentaje_incremento_mes = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Porcentaje de incremento mensual (%)"
    )

    frecuencia_incremento_meses = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="Cada cuántos meses se repite el incremento"
    )

    tipo_incremento = models.CharField(
        max_length=50,
        choices=[
            ('ninguno', 'Sin Incremento'),
            ('simple', 'Incremento a partir de un año'),
            ('frecuente', 'Incremento cada ciertos años'),
            ('temporal', 'Incremento temporal hasta un año específico')
        ],
        default='ninguno',
        verbose_name="Tipo de Incremento"
    )
    class Meta:
        db_table = 'contrato'
        verbose_name = 'Contrato'
        verbose_name_plural = 'Contratos'
        ordering = ['-creado_en']
    
    def __str__(self):
        return f"Contrato {self.id} - {self.arrendador.nombre} / {self.arrendatario.nombre}"
    
    def calcular_plazo_meses(self):
        """Calcula el plazo en meses basado en fecha_inicio y fecha_fin"""
        if self.fecha_inicio and self.fecha_fin:
            delta = self.fecha_fin - self.fecha_inicio
            return delta.days // 30
        return None


def documento_contrato_path(instance, filename):
    """Función para definir la ruta de almacenamiento de documentos"""
    return f"contratos/{instance.contrato.id}/{filename}"

class bonificacion(models.Model):
    """Tabla de bonificaciones"""
    nombre = models.CharField(max_length=150, verbose_name="Nombre")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    estado = models.BooleanField(default=True, verbose_name="Estado Activo")
    monto = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Monto")
    creado_en = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Creación")
    
    class Meta:
        db_table = 'bonificacion'
class DocumentoContrato(models.Model):
    """Tabla de documentos asociados a contratos"""
    TIPO_DOCUMENTO_CHOICES = [
        ('contrato_firmado', 'Contrato Firmado'),
        ('adenda', 'Adenda'),
        ('carta', 'Carta'),
        ('renovacion', 'Renovación'),
        ('otro', 'Otro'),
    ]
    
    contrato = models.ForeignKey(
        Contrato,
        on_delete=models.CASCADE,
        related_name='documentos',
        verbose_name="Contrato"
    )
    tipo_documento = models.CharField(
        max_length=50,
        choices=TIPO_DOCUMENTO_CHOICES,
        verbose_name="Tipo de Documento"
    )
    ruta_archivo = models.FileField(
        upload_to=documento_contrato_path,
        verbose_name="Archivo"
    )
    fecha_subida = models.DateTimeField(
        default=timezone.now,
        verbose_name="Fecha de Subida"
    )
    # URLs de documentos generados
    url_contrato = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="URL del Contrato",
        help_text="URL pública para descargar el contrato/adenda"
    )
    url_cronograma = models.URLField(
        max_length=500,
        blank=True,
        null=True,
        verbose_name="URL del Cronograma",
        help_text="URL pública para descargar el cronograma de pagos"
    )
    
    class Meta:
        db_table = 'documento_contrato'
        verbose_name = 'Documento de Contrato'
        verbose_name_plural = 'Documentos de Contratos'
        ordering = ['-fecha_subida']
    
    def __str__(self):
        return f"{self.get_tipo_documento_display()} - Contrato {self.contrato.id}"
    
    @property
    def nombre_archivo(self):
        """Retorna el nombre del archivo sin la ruta"""
        if self.ruta_archivo:
            return self.ruta_archivo.name.split('/')[-1]
        return None


class Consulta(models.Model):
    """Tabla de consultas principales (categorías de consultas)"""
    nombre = models.CharField(max_length=150, verbose_name="Nombre")
    tipo_cliente = models.ForeignKey(
        'TipoCliente', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='consultas',
        verbose_name="Tipo de Cliente"
    )
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    estado = models.BooleanField(default=True, verbose_name="Estado Activo")
    creado_en = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Creación")
    
    class Meta:
        db_table = 'consulta'
        verbose_name = 'Consulta'
        verbose_name_plural = 'Consultas'
    
    def __str__(self):
        return self.nombre


class SubConsulta(models.Model):
    """Tabla de subconsultas (tipos específicos de consultas)"""
    consulta = models.ForeignKey(
        Consulta, 
        on_delete=models.CASCADE, 
        related_name='subconsultas',
        verbose_name="Consulta"
    )
    nombre = models.CharField(max_length=150, verbose_name="Nombre")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    estado = models.BooleanField(default=True, verbose_name="Estado Activo")
    creado_en = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Creación")
    
    class Meta:
        db_table = 'subconsulta'
        verbose_name = 'SubConsulta'
        verbose_name_plural = 'SubConsultas'
    
    def __str__(self):
        return f"{self.consulta.nombre} - {self.nombre}"


class Componente(models.Model):
    """Tabla de componentes o módulos del sistema"""
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    path = models.TextField(blank=True, null=True, verbose_name="Path")
    order = models.TextField(blank=True, null=True, verbose_name="Order")
    seccion = models.TextField(blank=True, null=True, verbose_name="Secccion")

    class Meta:
        db_table = 'componente'
        verbose_name = 'Componente'
        verbose_name_plural = 'Componentes'
    
    def __str__(self):
        return self.nombre


class Perfil(models.Model):
    """Tabla de perfiles o roles"""
    nombre = models.CharField(max_length=100, unique=True, verbose_name="Nombre")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    componentes = models.ManyToManyField(
        Componente, 
        through='PerfilComponente',
        related_name='perfiles',
        verbose_name="Componentes"
    )
    estado = models.BooleanField(default=True, verbose_name="Estado Activo")
    class Meta:
        db_table = 'perfil'
        verbose_name = 'Perfil'
        verbose_name_plural = 'Perfiles'
    
    def __str__(self):
        return self.nombre


class PerfilComponente(models.Model):
    """Relación muchos a muchos: perfil ↔ componentes"""
    perfil = models.ForeignKey(
        Perfil, 
        on_delete=models.CASCADE,
        verbose_name="Perfil"
    )
    componente = models.ForeignKey(
        Componente, 
        on_delete=models.CASCADE,
        verbose_name="Componente"
    )
    
    class Meta:
        db_table = 'perfil_componente'
        unique_together = ('perfil', 'componente')
        verbose_name = 'Perfil Componente'
        verbose_name_plural = 'Perfil Componentes'
    
    def __str__(self):
        return f"{self.perfil.nombre} - {self.componente.nombre}"


class PerfilUsuario(models.Model):
    """Relación muchos a muchos: perfil ↔ usuarios"""
    perfil = models.ForeignKey(
        Perfil, 
        on_delete=models.CASCADE,
        verbose_name="Perfil"
    )
    usuario = models.ForeignKey(
        Usuario, 
        on_delete=models.CASCADE,
        verbose_name="Usuario"
    )
    
    class Meta:
        db_table = 'perfil_usuario'
        unique_together = ('perfil', 'usuario')
        verbose_name = 'Perfil Usuario'
        verbose_name_plural = 'Perfil Usuarios'
    
    def __str__(self):
        return f"{self.usuario.nombre} - {self.perfil.nombre}"





# ---------------------------
# Utilidades / Mixins
# ---------------------------

class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class UUIDPrimaryKey(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


# ---------------------------
# Catálogos (Modelos para almacenar en BD)
# ---------------------------

class Priority(models.Model):
    """Prioridades de tickets"""
    code = models.CharField(max_length=20, unique=True, db_index=True)
    name = models.CharField(max_length=50)
    order = models.PositiveIntegerField(default=0)
    color = models.CharField(max_length=7, default="#000000")  # Hex color
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'priority'
        verbose_name = 'Prioridad'
        verbose_name_plural = 'Prioridades'
        ordering = ['order']
    
    def __str__(self):
        return self.name


class TicketStatus(models.Model):
    """Estados de tickets"""
    code = models.CharField(max_length=20, unique=True, db_index=True)
    name = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    is_final = models.BooleanField(default=False)  # Estado final (cerrado, cancelado)
    color = models.CharField(max_length=7, default="#000000")
    is_active = models.BooleanField(default=True)
    order = models.CharField(max_length=7, default="1")
    class Meta:
        db_table = 'ticket_status'
        verbose_name = 'Estado de Ticket'
        verbose_name_plural = 'Estados de Tickets'
        ordering = ['id']
    
    def __str__(self):
        return self.name

class Channel(models.Model):
    """Canales de comunicación"""
    code = models.CharField(max_length=20, unique=True, db_index=True)
    name = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'channel'
        verbose_name = 'Canal'
        verbose_name_plural = 'Canales'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Team(UUIDPrimaryKey, TimeStampedModel):
    """Colas/equipos (RRHH general, Nóminas, Beneficios, etc.)"""
    name = models.CharField(max_length=80, unique=True)
    description = models.TextField(blank=True)
    # Horario simple para SLA (opcional; si no, se asume 24/7)
    business_hours_start = models.TimeField(null=True, blank=True)
    business_hours_end = models.TimeField(null=True, blank=True)
    works_mon = models.BooleanField(default=True)
    works_tue = models.BooleanField(default=True)
    works_wed = models.BooleanField(default=True)
    works_thu = models.BooleanField(default=True)
    works_fri = models.BooleanField(default=True)
    works_sat = models.BooleanField(default=False)
    works_sun = models.BooleanField(default=False)

    class Meta:
        db_table = 'team'
        verbose_name = 'Equipo'
        verbose_name_plural = 'Equipos'

    def __str__(self):
        return self.name


class Agent(UUIDPrimaryKey, TimeStampedModel):
    """Agente de atención (usuario del sistema)"""
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="agent")
    teams = models.ManyToManyField(Team, related_name="agents", blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        db_table = 'agent'
        verbose_name = 'Agente'
        verbose_name_plural = 'Agentes'

    def __str__(self):
        return f"{self.user}"


class Category(UUIDPrimaryKey, TimeStampedModel):
    name = models.CharField(max_length=80, unique=True)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.SET_NULL, related_name='children')
    description = models.TextField(blank=True)

    class Meta:
        db_table = 'category'
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'

    def __str__(self):
        return self.name


class SLAPolicy(UUIDPrimaryKey, TimeStampedModel):
    """
    Matriz SLA por categoría + prioridad.
    - response_time: tiempo objetivo para primera respuesta
    - resolve_time: tiempo objetivo para resolución
    """
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name="sla_policies")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="sla_policies")
    priority = models.ForeignKey(Priority, on_delete=models.CASCADE, related_name="sla_policies")
    response_time = models.DurationField(default=timedelta(hours=4))
    resolve_time = models.DurationField(default=timedelta(hours=24))
    active = models.BooleanField(default=True)

    class Meta:
        db_table = 'sla_policy'
        unique_together = ("team", "category", "priority")
        verbose_name = 'Política SLA'
        verbose_name_plural = 'Políticas SLA'

    def __str__(self):
        return f"SLA {self.team} / {self.category} / {self.priority}"


# ---------------------------
# Núcleo de Tickets
# ---------------------------

class Ticket(UUIDPrimaryKey, TimeStampedModel):
    number = models.CharField(max_length=90, unique=True, null=True, db_index=True)  # ej. TKT-2025-000123
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="requested_tickets"
    )
    cliente = models.ForeignKey(
        'Cliente', on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets",
        verbose_name="Cliente"
    )
    team = models.ForeignKey(Team, on_delete=models.PROTECT, null=True, blank=True, related_name="tickets")
    agent = models.ForeignKey(Agent, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_tickets")

    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets")
    sub_consulta = models.ForeignKey(
        'SubConsulta', on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets",
        verbose_name="SubConsulta"
    )
    priority = models.ForeignKey(Priority, on_delete=models.SET_NULL, null=True, related_name="tickets")
    status = models.ForeignKey(TicketStatus, on_delete=models.SET_NULL, null=True, related_name="tickets")
    channel = models.ForeignKey(Channel, on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets")

    # SLA
    sla_policy = models.ForeignKey(SLAPolicy, on_delete=models.SET_NULL, null=True, blank=True, related_name="tickets")
    first_response_due_at = models.DateTimeField(null=True, blank=True)
    resolve_due_at = models.DateTimeField(null=True, blank=True)
    first_responded_at = models.DateTimeField(null=True, blank=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    is_sla_response_breached = models.BooleanField(default=False)
    is_sla_resolve_breached = models.BooleanField(default=False)

    # Campos varios
    tags = models.JSONField(default=list, null=True, blank=True)  # ['boleta', 'eps', ...]
    extra = models.JSONField(default=dict, null=True, blank=True) # metadatos (DNI, sede, etc.)

    class Meta:
        db_table = 'ticket'
        verbose_name = 'Ticket'
        verbose_name_plural = 'Tickets'
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["priority"]),
            models.Index(fields=["team", "status"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        return f"{self.number} · {self.title}"

    # ---------- Lógica SLA (simplificada 24/7 o con horario del Team) ----------
    def set_sla_targets(self, now=None):
        """
        Define first_response_due_at y resolve_due_at a partir de la SLAPolicy.
        Si el Team tiene horario, puedes extender esto para contar horas hábiles.
        """
        now = now or timezone.now()
        if not self.sla_policy:
            # intenta obtener una política por team+category+priority
            policy = SLAPolicy.objects.filter(
                team=self.team, category=self.category, priority=self.priority, active=True
            ).first()
            self.sla_policy = policy

        if self.sla_policy:
            self.first_response_due_at = now + self.sla_policy.response_time
            self.resolve_due_at = now + self.sla_policy.resolve_time

    def update_sla_flags(self, now=None):
        now = now or timezone.now()
        if self.first_response_due_at and not self.first_responded_at:
            self.is_sla_response_breached = now > self.first_response_due_at
        if self.resolve_due_at and not self.resolved_at:
            self.is_sla_resolve_breached = now > self.resolve_due_at
    # Generar número de ticket automáticamente
    """ def save(self, *args, **kwargs):
        super().save(*args, **kwargs)  # guardar primero para obtener id/created_at
        if not self.number:
            self.number = f"TKT-{self.created_at.year}-{str(self.id).zfill(6)}"
            super().save(update_fields=['number']) """

    def save(self, *args, **kwargs):
        nuevo = self._state.adding
        super().save(*args, **kwargs)
        if nuevo and not self.number:
            short = shortuuid.encode(self.id)[:6].upper()  # 6–8 chars suele bastar
            year = self.created_at.year % 100
            self.number = f"TKT-{year:02d}-{short}"  # p.ej. TKT-25-9K3A2B
            super().save(update_fields=["number"])

class HistorialTicketStatus(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE)
    estado = models.ForeignKey(TicketStatus, on_delete=models.PROTECT, null=True)
    descripcion = models.TextField(blank=True, null=True)
    justificacion = models.TextField(blank=True, null=True)
    cambiado_por_id = models.TextField(blank=True, null=True)
    fecha_cambio = models.DateTimeField(auto_now_add=True)

    class Meta:
            db_table = 'history_ticket_status'
    def __str__(self):
            return self.descripcion
class TicketParticipant(UUIDPrimaryKey, TimeStampedModel):
    """Observadores/CC del ticket (colaboradores involucrados)"""
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="participants")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ticket_participations")
    is_requester = models.BooleanField(default=False)   # marca si es el solicitante
    is_watcher = models.BooleanField(default=True)

    class Meta:
        db_table = 'ticket_participant'
        unique_together = ("ticket", "user")
        verbose_name = 'Participante de Ticket'
        verbose_name_plural = 'Participantes de Tickets'


class EventKind(models.Model):
    """Tipos de eventos de tickets"""
    code = models.CharField(max_length=32, unique=True, db_index=True)
    name = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)  # Para iconos en frontend
    color = models.CharField(max_length=7, default="#000000")
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'event_kind'
        verbose_name = 'Tipo de Evento'
        verbose_name_plural = 'Tipos de Eventos'
    
    def __str__(self):
        return self.name


class TicketEvent(UUIDPrimaryKey, TimeStampedModel):
    """Historial inmutable de cambios/acciones"""
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="events")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    kind = models.ForeignKey(EventKind, on_delete=models.PROTECT, related_name="events")
    from_value = models.JSONField(default=dict, blank=True)
    to_value = models.JSONField(default=dict, blank=True)
    note = models.TextField(blank=True)

    class Meta:
        db_table = 'ticket_event'
        verbose_name = 'Evento de Ticket'
        verbose_name_plural = 'Eventos de Tickets'
        ordering = ["created_at"]


class TicketComment(UUIDPrimaryKey, TimeStampedModel):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    body = models.TextField()
    is_internal = models.BooleanField(default=True)  # true = nota interna (no visible para solicitante)

    class Meta:
        db_table = 'ticket_comment'
        verbose_name = 'Comentario de Ticket'
        verbose_name_plural = 'Comentarios de Tickets'

    def __str__(self):
        return f"Comment {self.ticket.number} by {self.author}"


def ticket_attachment_path(instance, filename):
    return f"tickets/{instance.ticket.number}/{filename}"


class TicketAttachment(UUIDPrimaryKey, TimeStampedModel):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="attachments")
    uploader = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    file = models.FileField(upload_to=ticket_attachment_path)
    mime = models.CharField(max_length=120, blank=True)
    size = models.PositiveIntegerField(default=0)  # bytes

    class Meta:
        db_table = 'ticket_attachment'
        verbose_name = 'Adjunto de Ticket'
        verbose_name_plural = 'Adjuntos de Tickets'


class SatisfactionSurvey(UUIDPrimaryKey, TimeStampedModel):
    """Encuesta post atención simple (CSAT/NPS corto)"""
    ticket = models.OneToOneField(Ticket, on_delete=models.CASCADE, related_name="survey")
    rating = models.PositiveSmallIntegerField()  # 1-5
    comment = models.TextField(blank=True)
    meta = models.JSONField(default=dict, blank=True)  # canal, ip, etc.

    class Meta:
        db_table = 'satisfaction_survey'
        verbose_name = 'Encuesta de Satisfacción'
        verbose_name_plural = 'Encuestas de Satisfacción'


# ---------------------------
# Integración Chatbot / WhatsApp
# ---------------------------

class ChatPlatform(models.Model):
    """Plataformas de chat"""
    code = models.CharField(max_length=20, unique=True, db_index=True)
    name = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'chat_platform'
        verbose_name = 'Plataforma de Chat'
        verbose_name_plural = 'Plataformas de Chat'
    
    def __str__(self):
        return self.name


class ChatSession(UUIDPrimaryKey, TimeStampedModel):
    """
    Sesión de chat con el colaborador (identificada por teléfono u otro id).
    Permite re-abrir contexto, validar DNI, etc.
    """
    platform = models.ForeignKey(ChatPlatform, on_delete=models.PROTECT, related_name="sessions", null=True)
    external_session_id = models.CharField(max_length=120, blank=True, db_index=True, null=True)  # id proveedor (Twilio, 360, Meta)
    phone_e164 = models.CharField(max_length=20, blank=True, db_index=True, null=True)  # +51...
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    wa_id = models.CharField(max_length=20, blank=True, db_index=True)  
    display_phone_number = models.CharField(max_length=50, blank=True, db_index=True)  
    phone_number_id = models.CharField(max_length=50, blank=True, db_index=True)  
    is_active = models.BooleanField(default=True)
    last_activity = models.DateTimeField(auto_now=True)
    extra = models.JSONField(default=dict, blank=True,null=True)  # flags de validación, DNI, sede, etc.
    state = models.CharField(max_length=50, blank=True,null=True)
    consulta_id = models.CharField(max_length=50, blank=True,null=True)  
    subconsulta_id = models.CharField(max_length=50, blank=True,null=True)  

    class Meta:
        db_table = 'chat_session'
        verbose_name = 'Sesión de Chat'
        verbose_name_plural = 'Sesiones de Chat'
        indexes = [models.Index(fields=["platform", "phone_e164"])]

    def __str__(self):
        return f"{self.platform} · {self.phone_e164 or self.external_session_id}"


class ChatMessage(UUIDPrimaryKey, TimeStampedModel):
    """
    Mensaje individual dentro de una sesión (útil para auditoría y RAG).
    """
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name="messages")
    direction = models.CharField(max_length=8, choices=[("in", "IN"), ("out", "OUT")], default="in",null=True)
    message = models.TextField(blank=True,null=True)
    payload = models.JSONField(default=dict, blank=True,null=True)      # raw del proveedor
    provider_message_id = models.CharField(max_length=120, blank=True, db_index=True)
    intent = models.CharField(max_length=80, blank=True,null=True)      # clasificación IA (opcional)
    entities = models.JSONField(default=dict, blank=True,null=True)     # extracción IA
    related_ticket = models.ForeignKey("Ticket", null=True, blank=True, on_delete=models.SET_NULL, related_name="chat_messages")
    sender=models.CharField(max_length=80, blank=True,null=True) 

    class Meta:
        db_table = 'chat_message'
        verbose_name = 'Mensaje de Chat'
        verbose_name_plural = 'Mensajes de Chat'
        indexes = [
            models.Index(fields=["provider_message_id"]),
            models.Index(fields=["created_at"]),
        ]


class TicketSourceLink(UUIDPrimaryKey, TimeStampedModel):
    """
    Enlace Ticket ↔ Origen externo (chat/whatsapp/email).
    Útil cuando el ticket se creó automáticamente desde el chatbot.
    """
    ticket = models.OneToOneField(Ticket, on_delete=models.CASCADE, related_name="source_link")
    session = models.ForeignKey(ChatSession, on_delete=models.SET_NULL, null=True, related_name="created_tickets")
    first_message = models.ForeignKey(ChatMessage, on_delete=models.SET_NULL, null=True, related_name="origin_of_ticket")
    metadata = models.JSONField(default=dict, blank=True)  # ej. prompt IA, score, versión del bot

    class Meta:
        db_table = 'ticket_source_link'
        verbose_name = 'Enlace de Origen de Ticket'
        verbose_name_plural = 'Enlaces de Origen de Tickets'


# Señales para WebSocket
@receiver(post_save, sender=HistorialTicketStatus)
def send_historial_websocket_notification(sender, instance, created, **kwargs):
    """Enviar notificación por WebSocket cuando se crea un nuevo historial"""
    if created:
        try:
            from .websocket_service import WebSocketService
            from .serializers import HistorialTicketStatusSerializer
            
            
            # Serializar el historial creado
            serializer = HistorialTicketStatusSerializer(instance)
            historial_data = serializer.data
            
            # Enviar notificación por WebSocket
            WebSocketService.send_historial_notification(
                ticket_id=instance.ticket.id,
                historial_data=historial_data
            )
            
            # También enviar lista actualizada de tickets
            WebSocketService.send_tickets_update()
            
        except Exception as e:
            # Log del error pero no interrumpir el flujo normal
            print(f"Error enviando notificación WebSocket: {e}")

# ---------------------------
# Propuestas de Renta
# ---------------------------

class PropuestaRenta(models.Model):
    """Tabla para almacenar propuestas de renta generadas por el simulador"""
    contrato = models.ForeignKey(
        Contrato,
        on_delete=models.CASCADE,
        related_name='propuestas_renta',
        verbose_name="Contrato"
    )
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='propuestas_renta',
        verbose_name="Usuario",
        null=True,
        blank=True
    )
    renta_mensual_actual = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Renta Mensual Original",null=True,blank=True
    )
    renta_mensual_propuesta = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Renta Mensual Propuesta",null=True,blank=True
    )
    plazo_meses_actual = models.IntegerField(
        verbose_name="Plazo Meses Original"
    )
    plazo_meses_reduccion = models.IntegerField(
        verbose_name="Plazo Meses Propuesta"
    )
    total_proyectado_actual= models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Total Original",null=True,blank=True
    )
    ahorro_porcentaje_proyectado = models.DecimalField(max_digits=8, decimal_places=4,null=True,blank=True)
    total_proyectado_propuesta = models.DecimalField(max_digits=15, decimal_places=2,null=True,blank=True)
    comision_negociador = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        verbose_name="Comisión Negociador"
    )
    tipo_moneda = models.CharField(
        max_length=3,
        choices=[('PEN', 'Soles (PEN)'), ('USD', 'Dólares (USD)')],
        default='PEN',
        verbose_name="Tipo Moneda"
    )
    estado = models.CharField(
        max_length=20,
        choices=[
            ('propuesta', 'Propuesta'),
            ('aceptada', 'Aceptada'),
            ('rechazada', 'Rechazada'),
            ('cancelada', 'Cancelada'),
        ],
        default='propuesta',
        verbose_name="Estado"
    )
    tipo = models.CharField(
        max_length=20,
        choices=[
            ('renegociacion', 'Renegociación'),
            ('renovacion', 'Renovación'),
        ],
        default='renegociacion',
        verbose_name="Tipo"
    )
    desde_rango = models.IntegerField(
        verbose_name="Desde Rango",
        null=True,
        blank=True
    )
    hasta_rango = models.IntegerField(
        verbose_name="Hasta Rango",
        null=True,
        blank=True
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    actualizado_en = models.DateTimeField(auto_now=True, verbose_name="Fecha de Actualización")
    
    class Meta:
        db_table = 'propuesta_renta'
        verbose_name = 'Propuesta de Renta'
        verbose_name_plural = 'Propuestas de Renta'
        ordering = ['-creado_en']
    
    def __str__(self):
        return f"Propuesta {self.id} - Contrato {self.contrato.id}"
    
    @property
    def ahorro_total(self):
        """Calcula el ahorro total entre la propuesta y el original"""
        return self.total_proyectado_actual - self.total_proyectado_propuesta

# ---------------------------
# Historial de Propuestas
# ---------------------------

class HistorialPropuesta(models.Model):
    """Registro de cambios en las propuestas de renta"""
    TIPOS_CAMBIO = [
        ('creacion', 'Creación'),
        ('estado', 'Cambio de Estado'),
        ('comentario', 'Comentario'),
        ('rechazo', 'Rechazo'),
        ('aceptacion', 'Aceptación'),
    ]
    
    propuesta = models.ForeignKey(
        PropuestaRenta,
        on_delete=models.CASCADE,
        related_name='historial',
        verbose_name="Propuesta"
    )
    tipo_cambio = models.CharField(
        max_length=20,
        choices=TIPOS_CAMBIO,
        verbose_name="Tipo de Cambio"
    )
    estado_anterior = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        verbose_name="Estado Anterior"
    )
    estado_nuevo = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        verbose_name="Estado Nuevo"
    )
    comentario = models.TextField(
        blank=True,
        null=True,
        verbose_name="Comentario"
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Usuario"
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    
    class Meta:
        db_table = 'historial_propuesta'
        verbose_name = 'Historial de Propuesta'
        verbose_name_plural = 'Historiales de Propuestas'
        ordering = ['-creado_en']
    
    def __str__(self):
        return f"Historial {self.id} - Propuesta {self.propuesta.id}"

# ---------------------------
# Tags para Propuestas
# ---------------------------

class TagPropuesta(models.Model):
    """Etiquetas personalizadas para propuestas"""
    nombre = models.CharField(
        max_length=50,
        verbose_name="Nombre"
    )
    color = models.CharField(
        max_length=7,
        default='#667eea',
        verbose_name="Color (hex)"
    )
    descripcion = models.TextField(
        blank=True,
        null=True,
        verbose_name="Descripción"
    )
    activo = models.BooleanField(
        default=True,
        verbose_name="Activo"
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    
    class Meta:
        db_table = 'tag_propuesta'
        verbose_name = 'Tag de Propuesta'
        verbose_name_plural = 'Tags de Propuestas'
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre

# ---------------------------
# Relación Propuesta-Tags
# ---------------------------

class PropuestaTag(models.Model):
    """Relación entre propuestas y tags"""
    propuesta = models.ForeignKey(
        PropuestaRenta,
        on_delete=models.CASCADE,
        related_name='tags',
        verbose_name="Propuesta"
    )
    tag = models.ForeignKey(
        TagPropuesta,
        on_delete=models.CASCADE,
        verbose_name="Tag"
    )
    asignado_en = models.DateTimeField(auto_now_add=True, verbose_name="Asignado en")
    
    class Meta:
        db_table = 'propuesta_tag'
        verbose_name = 'Propuesta Tag'
        verbose_name_plural = 'Propuesta Tags'
        unique_together = ('propuesta', 'tag')
    
    def __str__(self):
        return f"{self.propuesta.id} - {self.tag.nombre}"

# ---------------------------
# Notificaciones de Propuestas
# ---------------------------

class NotificacionPropuesta(models.Model):
    """Notificaciones para cambios de estado en propuestas"""
    TIPOS_NOTIFICACION = [
        ('aceptada', 'Propuesta Aceptada'),
        ('rechazada', 'Propuesta Rechazada'),
        ('cancelada', 'Propuesta Cancelada'),
        ('creada', 'Propuesta Creada'),
        ('comentario', 'Nuevo Comentario'),
    ]
    
    propuesta = models.ForeignKey(
        PropuestaRenta,
        on_delete=models.CASCADE,
        related_name='notificaciones',
        verbose_name="Propuesta"
    )
    tipo = models.CharField(
        max_length=20,
        choices=TIPOS_NOTIFICACION,
        verbose_name="Tipo de Notificación"
    )
    titulo = models.CharField(
        max_length=200,
        verbose_name="Título"
    )
    mensaje = models.TextField(
        verbose_name="Mensaje"
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='notificaciones_propuestas',
        verbose_name="Usuario"
    )
    leido = models.BooleanField(
        default=False,
        verbose_name="Leído"
    )
    creado_en = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    
    class Meta:
        db_table = 'notificacion_propuesta'
        verbose_name = 'Notificación de Propuesta'
        verbose_name_plural = 'Notificaciones de Propuestas'
        ordering = ['-creado_en']
    
    def __str__(self):
        return f"Notificación {self.id} - {self.tipo}"

# ---------------------------
# Modelo para Figuras del Mapa
# ---------------------------

class MapaFigura(models.Model):
    """Tabla para almacenar figuras del mapa con coordenadas y color"""
    nombre = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        verbose_name="Nombre de la Figura"
    )
    coordenadas = models.JSONField(
        verbose_name="Coordenadas",
        help_text="Array de coordenadas. Para polígono: [[lat, lng], [lat, lng], ...]. Para punto: [lat, lng]"
    )
    color = models.CharField(
        max_length=7,
        default='#FF0000',
        verbose_name="Color (hex)",
        help_text="Color en formato hexadecimal (ej: #FF0000)"
    )
    tipo = models.CharField(
        max_length=20,
        choices=[
            ('punto', 'Punto'),
            ('linea', 'Línea'),
            ('poligono', 'Polígono'),
        ],
        default='poligono',
        verbose_name="Tipo de Figura"
    )
    descripcion = models.TextField(
        blank=True,
        null=True,
        verbose_name="Descripción"
    )
    activo = models.BooleanField(
        default=True,
        verbose_name="Activo"
    )
    creado_en = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de Creación"
    )
    actualizado_en = models.DateTimeField(
        auto_now=True,
        verbose_name="Fecha de Actualización"
    )
    
    class Meta:
        db_table = 'mapa_figura'
        verbose_name = 'Figura del Mapa'
        verbose_name_plural = 'Figuras del Mapa'
        ordering = ['-creado_en']
    
    def __str__(self):
        return f"{self.nombre or f'Figura {self.id}'} - {self.get_tipo_display()}"

