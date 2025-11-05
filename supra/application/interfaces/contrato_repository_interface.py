from abc import ABC, abstractmethod
from supra.domain.entities.contrato import Contrato

class ContratoRepositoryInterface(ABC):

    @abstractmethod
    def guardar(self, contrato: Contrato) -> Contrato:
        """Guarda un contrato y devuelve la entidad guardada."""
        pass

    @abstractmethod
    def listar(self) -> list[Contrato]:
        """Devuelve todos los contratos."""
        pass

    @abstractmethod
    def obtener_por_id(self, contrato_id: int) -> Contrato:
        pass