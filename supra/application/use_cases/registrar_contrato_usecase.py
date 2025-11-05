from datetime import date
from supra.domain.entities.contrato import Contrato
from supra.domain.entities.cliente import Cliente
from supra.domain.entities.representante_legal import RepresentanteLegal
from supra.domain.entities.ubigeo import Ubigeo
from supra.application.dto.contrato_dto import ContratoDTO
from supra.application.interfaces.contrato_repository_interface import ContratoRepositoryInterface

class RegistrarContratoUseCase:
    def __init__(self, contrato_repository: ContratoRepositoryInterface):
        self.contrato_repository = contrato_repository

    def execute(self, contrato_dto: ContratoDTO):
        """Registra un contrato nuevo a partir del DTO recibido."""

        # 🧠 Validaciones de negocio
        if contrato_dto.monto_mensual <= 0:
            raise ValueError("El monto mensual debe ser positivo.")

        if contrato_dto.nro_meses_adelanto < 0:
            raise ValueError("Los meses de adelanto no pueden ser negativos.")

        if contrato_dto.fecha_inicio < date.today():
            raise ValueError("La fecha de inicio no puede ser anterior a hoy.")

        # 🔧 Crear entidades del dominio
        arrendatario = Cliente(
            contrato_dto.arrendatario.nombre,
            contrato_dto.arrendatario.ruc,
            contrato_dto.arrendatario.direccion,
            contrato_dto.arrendatario.telefono
        )

        ubigeo = Ubigeo(
            contrato_dto.ubigeo.distrito,
            contrato_dto.ubigeo.provincia,
            contrato_dto.ubigeo.departamento
        )

        representantes = [
            RepresentanteLegal(rep.nombre, rep.dni)
            for rep in contrato_dto.representantes_legales
        ]

        contrato = Contrato(
            nombre_contrato=contrato_dto.nombre_contrato,
            arrendatario=arrendatario,
            direccion_local=contrato_dto.direccion_local,
            ubigeo=ubigeo,
            area=contrato_dto.area,
            nro_pisos=contrato_dto.nro_pisos,
            plazo=contrato_dto.plazo,
            fecha_inicio=contrato_dto.fecha_inicio,
            fecha_fin=contrato_dto.fecha_fin,
            monto_garantia=contrato_dto.monto_garantia,
            tipo_moneda=contrato_dto.tipo_moneda,
            monto_mensual=contrato_dto.monto_mensual,
            nro_meses_adelanto=contrato_dto.nro_meses_adelanto,
            monto_adelanto=contrato_dto.monto_adelanto,
            con_impuesto_renta=contrato_dto.con_impuesto_renta,
            porcentaje_impuesto_renta=contrato_dto.porcentaje_impuesto_renta,
            incremento_renta=contrato_dto.incremento_renta,
            renta_mensual_del_ultimo_periodo=contrato_dto.renta_mensual_del_ultimo_periodo,
            representantes_legales=representantes,
            estado_carga=contrato_dto.estado_carga
        )

        # 💾 Guardar contrato usando el repositorio
        contrato_guardado = self.contrato_repository.guardar(contrato)
        return contrato_guardado