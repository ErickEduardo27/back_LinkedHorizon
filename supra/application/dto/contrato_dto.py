from dataclasses import dataclass
from datetime import date
from typing import List

@dataclass
class RepresentanteLegalDTO:
    nombre: str
    dni: str

@dataclass
class ClienteDTO:
    nombre: str
    ruc: str
    direccion: str
    telefono: str = ""

@dataclass
class UbigeoDTO:
    distrito: str
    provincia: str
    departamento: str

@dataclass
class ContratoDTO:
    nombre_contrato: str
    arrendatario: ClienteDTO
    direccion_local: str
    ubigeo: UbigeoDTO
    area: str
    nro_pisos: int
    plazo: str
    fecha_inicio: date
    fecha_fin: date
    monto_garantia: float
    tipo_moneda: str
    monto_mensual: float
    nro_meses_adelanto: int
    monto_adelanto: float
    con_impuesto_renta: bool
    porcentaje_impuesto_renta: str
    incremento_renta: str
    renta_mensual_del_ultimo_periodo: float
    representantes_legales: List[RepresentanteLegalDTO]
    estado_carga: str