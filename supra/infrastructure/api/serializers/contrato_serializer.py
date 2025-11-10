from supra import serializers


class ContratoResponseSerializer(serializers.Serializer):
    nombre_contrato = serializers.CharField()
    arrendatario = ClienteSerializer()
    direccion_local = serializers.CharField()
    ubigeo = UbigeoSerializer()
    area = serializers.CharField()
    nro_pisos = serializers.IntegerField()
    plazo = serializers.CharField()
    fecha_inicio = serializers.DateField()
    fecha_fin = serializers.DateField(allow_null=True)
    monto_garantia = serializers.FloatField()
    tipo_moneda = serializers.CharField()
    monto_mensual = serializers.FloatField()
    nro_meses_adelanto = serializers.IntegerField()
    monto_adelanto = serializers.FloatField()
    con_impuesto_renta = serializers.BooleanField()
    porcentaje_impuesto_renta = serializers.CharField()
    incremento_renta = serializers.CharField()
    renta_mensual_del_ultimo_periodo = serializers.FloatField()
    representantes_legales = RepresentanteLegalSerializer(many=True)
    estado_carga = serializers.CharField()