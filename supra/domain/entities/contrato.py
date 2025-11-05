from datetime import date
from .cliente import Cliente
from .representante_legal import RepresentanteLegal
from .ubigeo import Ubigeo

class Contrato:
    def __init__(
        self,
        nombre_contrato: str,
        arrendatario: Cliente,
        direccion_local: str,
        ubigeo: Ubigeo,
        area: str,
        nro_pisos: int,
        plazo: str,
        fecha_inicio: date,
        fecha_fin: date,
        monto_garantia: float,
        tipo_moneda: str,
        monto_mensual: float,
        nro_meses_adelanto: int,
        monto_adelanto: float,
        con_impuesto_renta: bool,
        porcentaje_impuesto_renta: str,
        incremento_renta: str,
        renta_mensual_del_ultimo_periodo: float,
        representantes_legales: list[RepresentanteLegal],
        estado_carga: str
    ):
        self.nombre_contrato = nombre_contrato
        self.arrendatario = arrendatario
        self.direccion_local = direccion_local
        self.ubigeo = ubigeo
        self.area = area
        self.nro_pisos = nro_pisos
        self.plazo = plazo
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.monto_garantia = monto_garantia
        self.tipo_moneda = tipo_moneda
        self.monto_mensual = monto_mensual
        self.nro_meses_adelanto = nro_meses_adelanto
        self.monto_adelanto = monto_adelanto
        self.con_impuesto_renta = con_impuesto_renta
        self.porcentaje_impuesto_renta = porcentaje_impuesto_renta
        self.incremento_renta = incremento_renta
        self.renta_mensual_del_ultimo_periodo = renta_mensual_del_ultimo_periodo
        self.representantes_legales = representantes_legales
        self.estado_carga = estado_carga

    def __repr__(self):
        return f"<Contrato {self.nombre_contrato} ({self.arrendatario.nombre})>"

    # Lógica pura del dominio
    def calcular_renta_total_adelantada(self) -> float:
        """Devuelve el total a pagar por meses adelantados."""
        return self.monto_mensual * self.nro_meses_adelanto

    def verificar_vigencia(self, fecha: date) -> bool:
        """Devuelve True si el contrato está vigente en una fecha dada."""
        return self.fecha_inicio <= fecha <= (self.fecha_fin or fecha)

    def obtener_ubicacion_completa(self) -> str:
        """Devuelve dirección completa con ubicación."""
        return f"{self.direccion_local}, {self.ubigeo.distrito}, {self.ubigeo.provincia}, {self.ubigeo.departamento}"