from abc import ABC, abstractmethod


class Persona(ABC):
    def __init__(self, nombre: str, documento: str, edad: int) -> None:
        self.__nombre: str = ""
        self.__documento: str = ""
        self.__edad: int = 0

        self.nombre = nombre
        self.documento = documento
        self.edad = edad

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("El nombre debe ser una cadena de texto no vacía.")
        self.__nombre = valor.strip()

    @property
    def documento(self) -> str:
        return self.__documento

    @documento.setter
    def documento(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("El documento debe ser una cadena de texto no vacía.")
        self.__documento = valor.strip()

    @property
    def edad(self) -> int:
        return self.__edad

    @edad.setter
    def edad(self, valor: int) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise TypeError("La edad debe ser un número entero.")
        if valor <= 0 or valor > 120:
            raise ValueError("La edad debe estar comprendida entre 1 y 120 años.")
        self.__edad = valor

    @abstractmethod
    def obtener_rol(self) -> str:
        pass

    @abstractmethod
    def mostrar_informacion(self) -> str:
        pass
