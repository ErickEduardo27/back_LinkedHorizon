class Cliente:
    def __init__(self, nombre: str, ruc_or_dni: str, direccion: str, telefono: str = None):
        self.nombre = nombre
        self.ruc_or_dni = ruc_or_dni
        self.direccion = direccion
        self.telefono = telefono

    def __repr__(self):
        return f"<Cliente {self.nombre} - RUC: {self.ruc_or_dni}>"