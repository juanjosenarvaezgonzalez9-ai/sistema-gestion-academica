from modelos.persona import Persona


class Profesor(Persona):
    def __init__(
        self,
        nombre: str,
        documento: str,
        edad: int,
        profesion: str,
        codigo: str,
        especialidad: str,
    ) -> None:
        super().__init__(nombre=nombre, documento=documento, edad=edad)
        self.__profesion: str = ""
        self.__codigo: str = ""
        self.__especialidad: str = ""

        self.profesion = profesion
        self.codigo = codigo
        self.especialidad = especialidad

    @property
    def profesion(self) -> str:
        return self.__profesion

    @profesion.setter
    def profesion(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("La profesión debe ser una cadena de texto no vacía.")
        self.__profesion = valor.strip()

    @property
    def codigo(self) -> str:
        return self.__codigo

    @codigo.setter
    def codigo(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("El código del profesor debe ser una cadena de texto no vacía.")
        self.__codigo = valor.strip()

    @property
    def especialidad(self) -> str:
        return self.__especialidad

    @especialidad.setter
    def especialidad(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("La especialidad debe ser una cadena de texto no vacía.")
        self.__especialidad = valor.strip()

    def obtener_rol(self) -> str:
        return "Profesor"

    def mostrar_informacion(self) -> str:
        return (
            f"[{self.obtener_rol()}] {self.nombre} | "
            f"Documento: {self.documento} | Edad: {self.edad} | "
            f"Código: {self.codigo} | Profesión: {self.profesion} | "
            f"Especialidad: {self.especialidad}"
        )
