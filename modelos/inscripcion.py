from datetime import date, datetime
from typing import Optional

from modelos.aprendiz import Aprendiz
from modelos.curso import Curso


class Inscripcion:
    ESTADOS_VALIDOS: tuple[str, ...] = ("Activa", "Finalizada", "Cancelada")

    def __init__(
        self,
        aprendiz: Aprendiz,
        curso: Curso,
        fecha_inscripcion: Optional[str] = None,
        estado: str = "Activa",
    ) -> None:
        if not isinstance(aprendiz, Aprendiz):
            raise TypeError("Se esperaba una instancia de Aprendiz.")
        if not isinstance(curso, Curso):
            raise TypeError("Se esperaba una instancia de Curso.")

        self.__aprendiz: Aprendiz = aprendiz
        self.__curso: Curso = curso
        self.__fecha_inscripcion: str = ""
        self.__estado: str = ""

        self.fecha_inscripcion = (
            date.today().isoformat() if fecha_inscripcion is None else fecha_inscripcion
        )
        self.estado = estado

    @staticmethod
    def generar_clave(documento_aprendiz: str, codigo_curso: str) -> str:
        if not isinstance(documento_aprendiz, str) or not documento_aprendiz.strip():
            raise ValueError(
                "El documento del aprendiz debe ser una cadena de texto no vacía."
            )
        if not isinstance(codigo_curso, str) or not codigo_curso.strip():
            raise ValueError(
                "El código del curso debe ser una cadena de texto no vacía."
            )
        return f"{documento_aprendiz.strip()}::{codigo_curso.strip()}"

    @property
    def clave(self) -> str:
        return self.generar_clave(self.__aprendiz.documento, self.__curso.codigo)

    @property
    def aprendiz(self) -> Aprendiz:
        return self.__aprendiz

    @property
    def curso(self) -> Curso:
        return self.__curso

    @property
    def fecha_inscripcion(self) -> str:
        return self.__fecha_inscripcion

    @fecha_inscripcion.setter
    def fecha_inscripcion(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("La fecha de inscripción debe ser una cadena en formato ISO.")
        fecha_limpia = valor.strip()
        try:
            datetime.fromisoformat(fecha_limpia)
        except ValueError as error:
            raise ValueError(
                "La fecha de inscripción debe tener un formato ISO válido (ej. YYYY-MM-DD)."
            ) from error
        self.__fecha_inscripcion = fecha_limpia

    @property
    def estado(self) -> str:
        return self.__estado

    @estado.setter
    def estado(self, valor: str) -> None:
        if not isinstance(valor, str) or valor.strip() not in self.ESTADOS_VALIDOS:
            estados = ", ".join(self.ESTADOS_VALIDOS)
            raise ValueError(f"El estado debe ser uno de los siguientes: {estados}.")
        self.__estado = valor.strip()

    def mostrar_informacion(self) -> str:
        return (
            f"[Inscripción {self.clave}] Aprendiz: {self.aprendiz.nombre} "
            f"(Doc: {self.aprendiz.documento}) | Curso: {self.curso.nombre} "
            f"(Cód: {self.curso.codigo}) | Fecha: {self.fecha_inscripcion} | "
            f"Estado: {self.estado}"
        )
