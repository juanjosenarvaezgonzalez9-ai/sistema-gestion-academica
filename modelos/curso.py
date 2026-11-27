from typing import Optional

from modelos.modalidad import ModalidadCurso
from modelos.profesor import Profesor


class Curso:
    def __init__(
        self,
        codigo: str,
        nombre: str,
        descripcion: str,
        duracion_horas: int,
        modalidad: ModalidadCurso,
        profesor: Optional[Profesor] = None,
    ) -> None:
        self.__codigo: str = ""
        self.__nombre: str = ""
        self.__descripcion: str = ""
        self.__duracion_horas: int = 0
        self.__modalidad: ModalidadCurso
        self.__profesor: Optional[Profesor] = None

        self.codigo = codigo
        self.nombre = nombre
        self.descripcion = descripcion
        self.duracion_horas = duracion_horas
        self.modalidad = modalidad

        if profesor is not None:
            self.asignar_profesor(profesor)

    @property
    def codigo(self) -> str:
        return self.__codigo

    @codigo.setter
    def codigo(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("El código del curso debe ser una cadena de texto no vacía.")
        self.__codigo = valor.strip()

    @property
    def nombre(self) -> str:
        return self.__nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("El nombre del curso debe ser una cadena de texto no vacía.")
        self.__nombre = valor.strip()

    @property
    def descripcion(self) -> str:
        return self.__descripcion

    @descripcion.setter
    def descripcion(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(
                "La descripción del curso debe ser una cadena de texto no vacía."
            )
        self.__descripcion = valor.strip()

    @property
    def duracion_horas(self) -> int:
        return self.__duracion_horas

    @duracion_horas.setter
    def duracion_horas(self, valor: int) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise TypeError("La duración en horas debe ser un número entero.")
        if valor <= 0:
            raise ValueError("La duración en horas debe ser un entero positivo.")
        self.__duracion_horas = valor

    @property
    def modalidad(self) -> ModalidadCurso:
        return self.__modalidad

    @modalidad.setter
    def modalidad(self, valor: ModalidadCurso) -> None:
        if not isinstance(valor, ModalidadCurso):
            raise TypeError("La modalidad debe ser una instancia de ModalidadCurso.")
        self.__modalidad = valor

    @property
    def profesor(self) -> Optional[Profesor]:
        return self.__profesor

    def asignar_profesor(self, profesor: Profesor) -> None:
        if not isinstance(profesor, Profesor):
            raise TypeError("Se esperaba una instancia de Profesor.")
        self.__profesor = profesor

    def mostrar_informacion(self) -> str:
        info_profesor = (
            f"{self.__profesor.nombre} (Cód: {self.__profesor.codigo})"
            if self.__profesor is not None
            else "Sin asignar"
        )
        return (
            f"[Curso {self.codigo}] {self.nombre} | "
            f"Modalidad: {self.modalidad.obtener_tipo()} | "
            f"Duración: {self.duracion_horas} h | "
            f"Profesor: {info_profesor} | "
            f"Descripción: {self.descripcion}"
        )
