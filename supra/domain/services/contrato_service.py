from datetime import date
from ..entities.contrato import Contrato

class ContratoService:
    def __init__(self, contrato_repo):
        self.contrato_repo = contrato_repo

    def registrar_contrato(self, contrato: Contrato):
        # Ejemplo de validación de dominio
        if contrato.monto_mensual <= 0:
            raise ValueError("El monto mensual debe ser positivo.")
        if contrato.fecha_inicio < date.today():
            raise ValueError("La fecha de inicio no puede ser anterior a hoy.")

        return self.contrato_repo.guardar(contrato)