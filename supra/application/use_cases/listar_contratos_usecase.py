from supra.application.interfaces.contrato_repository_interface import ContratoRepositoryInterface
from supra.domain.entities.contrato import Contrato

class ListarContratosUseCase:
    def __init__(self, contrato_repository: ContratoRepositoryInterface):
        self.contrato_repository = contrato_repository

    def execute(self) -> list[Contrato]:
        """Devuelve una lista de contratos desde el repositorio."""
        return self.contrato_repository.listar()