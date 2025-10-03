from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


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
    
    def __str__(self):
        return f"{self.nombre} ({self.email})"


class Cliente(models.Model):
    """Tabla de clientes (empresa o persona que genera tickets)"""
    nombre = models.CharField(max_length=150, verbose_name="Nombre")
    ruc = models.CharField(max_length=20, blank=True, null=True, verbose_name="RUC")
    direccion = models.TextField(blank=True, null=True, verbose_name="Dirección")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    email = models.EmailField(blank=True, null=True, verbose_name="Email")
    creado_en = models.DateTimeField(default=timezone.now, verbose_name="Fecha de Creación")
    
    class Meta:
        db_table = 'cliente'
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
    
    def __str__(self):
        return self.nombre


class Componente(models.Model):
    """Tabla de componentes o módulos del sistema"""
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    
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
