class Ubigeo:
    def __init__(self, distrito: str, provincia: str, departamento: str):
        self.distrito = distrito
        self.provincia = provincia
        self.departamento = departamento

    def __repr__(self):
        return f"<Ubigeo {self.distrito}, {self.provincia}, {self.departamento}>"

    def codigo_completo(self) -> str:
        """Ejemplo de método útil para concatenar las zonas."""
        return f"{self.departamento}-{self.provincia}-{self.distrito}"