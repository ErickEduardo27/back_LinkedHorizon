from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from supra.infrastructure.api.serializers.contrato_serializer import (
    ContratoSerializer,
    ContratoResponseSerializer
)
from supra.application.dto.contrato_dto import *
from supra.application.use_cases.registrar_contrato_usecase import RegistrarContratoUseCase
from supra.application.use_cases.listar_contratos_usecase import ListarContratosUseCase
from supra.infrastructure.persistence.contrato_repository_impl import ContratoRepositoryImpl


class ContratoController(APIView):
    """
    Endpoint para registrar y listar contratos inmobiliarios.
    """

    def post(self, request):
        serializer = ContratoSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data = serializer.validated_data
        repo = ContratoRepositoryImpl()
        use_case = RegistrarContratoUseCase(repo)

        dto = ContratoDTO(
            nombre_contrato=data["nombre_contrato"],
            arrendatario=ClienteDTO(**data["arrendatario"]),
            direccion_local=data["direccion_local"],
            ubigeo=UbigeoDTO(**data["ubigeo"]),
            area=data["area"],
            nro_pisos=data["nro_pisos"],
            plazo=data["plazo"],
            fecha_inicio=data["fecha_inicio"],
            fecha_fin=data.get("fecha_fin"),
            monto_garantia=data["monto_garantia"],
            tipo_moneda=data["tipo_moneda"],
            monto_mensual=data["monto_mensual"],
            nro_meses_adelanto=data["nro_meses_adelanto"],
            monto_adelanto=data["monto_adelanto"],
            con_impuesto_renta=data["con_impuesto_renta"],
            porcentaje_impuesto_renta=data["porcentaje_impuesto_renta"],
            incremento_renta=data["incremento_renta"],
            renta_mensual_del_ultimo_periodo=data["renta_mensual_del_ultimo_periodo"],
            representantes_legales=[
                RepresentanteLegalDTO(**rep) for rep in data["representantes_legales"]
            ],
            estado_carga=data["estado_carga"]
        )

        try:
            contrato_creado = use_case.execute(dto)
            return Response(
                {"message": "Contrato registrado correctamente", "nombre": contrato_creado.nombre_contrato},
                status=status.HTTP_201_CREATED
            )
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": f"Error interno: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def get(self, request):
        repo = ContratoRepositoryImpl()
        use_case = ListarContratosUseCase(repo)
        contratos = use_case.execute()

        serializer = ContratoResponseSerializer(contratos, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)