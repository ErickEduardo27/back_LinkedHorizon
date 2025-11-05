class RepresentanteLegal:
    def __init__(self, nombre: str, dni: str):
        self.nombre = nombre
        self.dni = dni

    def __repr__(self):
        return f"<RepresentanteLegal {self.nombre} ({self.dni})>"