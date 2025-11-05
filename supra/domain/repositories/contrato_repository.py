from abc import ABC, abstractmethod
from ..entities.contrato import Contrato

class ContratoRepository(ABC):

    @abstractmethod
    def guardar(self, contrato: Contrato) -> Contrato:
        pass

    @abstractmethod
    def obtener_por_id(self, contrato_id: int) -> Contrato:
        pass

    @abstractmethod
    def listar(self) -> list[Contrato]:
        pass

    @abstractmethod
    def eliminar(self, contrato_id: int) -> None:
        pass