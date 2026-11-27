from modelos.persona import Persona


class Aprendiz(Persona):
    def __init__(
        self,
        nombre: str,
        documento: str,
        edad: int,
        datos_contacto: str,
    ) -> None:
        super().__init__(nombre=nombre, documento=documento, edad=edad)
        self.__datos_contacto: str = ""
        self.datos_contacto = datos_contacto

    @property
    def datos_contacto(self) -> str:
        return self.__datos_contacto

    @datos_contacto.setter
    def datos_contacto(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(
                "Los datos de contacto deben ser una cadena de texto no vacía."
            )
        self.__datos_contacto = valor.strip()

    def obtener_rol(self) -> str:
        return "Aprendiz"

    def mostrar_informacion(self) -> str:
        return (
            f"[{self.obtener_rol()}] {self.nombre} | "
            f"Documento: {self.documento} | Edad: {self.edad} | "
            f"Contacto: {self.datos_contacto}"
        )
