from supra.application.interfaces.contrato_repository_interface import ContratoRepositoryInterface
from supra.domain.entities.contrato import Contrato
from supra.domain.entities.cliente import Cliente
from supra.domain.entities.representante_legal import RepresentanteLegal
from supra.domain.entities.ubigeo import Ubigeo

from supra.infrastructure.persistence.models import (
    ContratoModel, ClienteModel, RepresentanteLegalModel, UbigeoModel
)

class ContratoRepositoryImpl(ContratoRepositoryInterface):

    def guardar(self, contrato: Contrato) -> Contrato:
        # 🧩 Crear o recuperar entidades relacionadas
        cliente_obj, _ = ClienteModel.objects.get_or_create(
            ruc=contrato.arrendatario.ruc,
            defaults={
                "nombre": contrato.arrendatario.nombre,
                "direccion": contrato.arrendatario.direccion,
                "telefono": contrato.arrendatario.telefono
            }
        )

        ubigeo_obj, _ = UbigeoModel.objects.get_or_create(
            distrito=contrato.ubigeo.distrito,
            provincia=contrato.ubigeo.provincia,
            departamento=contrato.ubigeo.departamento
        )

        contrato_model = ContratoModel.objects.create(
            nombre_contrato=contrato.nombre_contrato,
            arrendatario=cliente_obj,
            direccion_local=contrato.direccion_local,
            ubigeo=ubigeo_obj,
            area=contrato.area,
            nro_pisos=contrato.nro_pisos,
            plazo=contrato.plazo,
            fecha_inicio=contrato.fecha_inicio,
            fecha_fin=contrato.fecha_fin,
            monto_garantia=contrato.monto_garantia,
            tipo_moneda=contrato.tipo_moneda,
            monto_mensual=contrato.monto_mensual,
            nro_meses_adelanto=contrato.nro_meses_adelanto,
            monto_adelanto=contrato.monto_adelanto,
            con_impuesto_renta=contrato.con_impuesto_renta,
            porcentaje_impuesto_renta=contrato.porcentaje_impuesto_renta,
            incremento_renta=contrato.incremento_renta,
            renta_mensual_del_ultimo_periodo=contrato.renta_mensual_del_ultimo_periodo,
            estado_carga=contrato.estado_carga
        )

        # Guardar representantes legales (ManyToMany)
        for rep in contrato.representantes_legales:
            rep_obj, _ = RepresentanteLegalModel.objects.get_or_create(
                dni=rep.dni,
                defaults={"nombre": rep.nombre}
            )
            contrato_model.representantes_legales.add(rep_obj)

        contrato_model.save()

        return contrato

    def listar(self) -> list[Contrato]:
        contratos = []
        for c in ContratoModel.objects.select_related("arrendatario", "ubigeo").prefetch_related("representantes_legales"):
            contratos.append(
                Contrato(
                    nombre_contrato=c.nombre_contrato,
                    arrendatario=Cliente(c.arrendatario.nombre, c.arrendatario.ruc, c.arrendatario.direccion, c.arrendatario.telefono),
                    direccion_local=c.direccion_local,
                    ubigeo=Ubigeo(c.ubigeo.distrito, c.ubigeo.provincia, c.ubigeo.departamento),
                    area=c.area,
                    nro_pisos=c.nro_pisos,
                    plazo=c.plazo,
                    fecha_inicio=c.fecha_inicio,
                    fecha_fin=c.fecha_fin,
                    monto_garantia=c.monto_garantia,
                    tipo_moneda=c.tipo_moneda,
                    monto_mensual=c.monto_mensual,
                    nro_meses_adelanto=c.nro_meses_adelanto,
                    monto_adelanto=c.monto_adelanto,
                    con_impuesto_renta=c.con_impuesto_renta,
                    porcentaje_impuesto_renta=c.porcentaje_impuesto_renta,
                    incremento_renta=c.incremento_renta,
                    renta_mensual_del_ultimo_periodo=c.renta_mensual_del_ultimo_periodo,
                    representantes_legales=[
                        RepresentanteLegal(rep.nombre, rep.dni)
                        for rep in c.representantes_legales.all()
                    ],
                    estado_carga=c.estado_carga
                )
            )
        return contratos

    def obtener_por_id(self, contrato_id: int) -> Contrato:
        c = ContratoModel.objects.get(id=contrato_id)
        return Contrato(
            nombre_contrato=c.nombre_contrato,
            arrendatario=Cliente(c.arrendatario.nombre, c.arrendatario.ruc, c.arrendatario.direccion, c.arrendatario.telefono),
            direccion_local=c.direccion_local,
            ubigeo=Ubigeo(c.ubigeo.distrito, c.ubigeo.provincia, c.ubigeo.departamento),
            area=c.area,
            nro_pisos=c.nro_pisos,
            plazo=c.plazo,
            fecha_inicio=c.fecha_inicio,
            fecha_fin=c.fecha_fin,
            monto_garantia=c.monto_garantia,
            tipo_moneda=c.tipo_moneda,
            monto_mensual=c.monto_mensual,
            nro_meses_adelanto=c.nro_meses_adelanto,
            monto_adelanto=c.monto_adelanto,
            con_impuesto_renta=c.con_impuesto_renta,
            porcentaje_impuesto_renta=c.porcentaje_impuesto_renta,
            incremento_renta=c.incremento_renta,
            renta_mensual_del_ultimo_periodo=c.renta_mensual_del_ultimo_periodo,
            representantes_legales=[
                RepresentanteLegal(rep.nombre, rep.dni)
                for rep in c.representantes_legales.all()
            ],
            estado_carga=c.estado_carga
        )
