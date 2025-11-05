from django.db import models

class ClienteModel(models.Model):
    nombre = models.CharField(max_length=255)
    ruc = models.CharField(max_length=11)
    direccion = models.TextField()
    telefono = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return self.nombre


class UbigeoModel(models.Model):
    distrito = models.CharField(max_length=100)
    provincia = models.CharField(max_length=100)
    departamento = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.distrito}, {self.provincia}, {self.departamento}"


class RepresentanteLegalModel(models.Model):
    nombre = models.CharField(max_length=255)
    dni = models.CharField(max_length=15)

    def __str__(self):
        return self.nombre


class ContratoModel(models.Model):
    nombre_contrato = models.CharField(max_length=255)
    arrendatario = models.ForeignKey(ClienteModel, on_delete=models.CASCADE, related_name="contratos")
    direccion_local = models.TextField()
    ubigeo = models.ForeignKey(UbigeoModel, on_delete=models.SET_NULL, null=True)
    area = models.CharField(max_length=50)
    nro_pisos = models.IntegerField()
    plazo = models.CharField(max_length=100)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField(blank=True, null=True)
    monto_garantia = models.FloatField()
    tipo_moneda = models.CharField(max_length=10)
    monto_mensual = models.FloatField()
    nro_meses_adelanto = models.IntegerField()
    monto_adelanto = models.FloatField()
    con_impuesto_renta = models.BooleanField(default=False)
    porcentaje_impuesto_renta = models.CharField(max_length=10)
    incremento_renta = models.CharField(max_length=100)
    renta_mensual_del_ultimo_periodo = models.FloatField()
    estado_carga = models.CharField(max_length=50)

    representantes_legales = models.ManyToManyField(RepresentanteLegalModel, related_name="contratos")

    def __str__(self):
        return f"{self.nombre_contrato} - {self.arrendatario.nombre}"