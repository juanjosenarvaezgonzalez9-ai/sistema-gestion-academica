from abc import ABC, abstractmethod


class ModalidadCurso(ABC):
    @abstractmethod
    def obtener_tipo(self) -> str:
        pass

    @abstractmethod
    def obtener_descripcion(self) -> str:
        pass

    def __str__(self) -> str:
        return self.obtener_tipo()


class FormacionTitulada(ModalidadCurso):
    def obtener_tipo(self) -> str:
        return "Formación Titulada"

    def obtener_descripcion(self) -> str:
        return "Programa orientado a la obtención de un título técnico o tecnológico."


class FormacionComplementaria(ModalidadCurso):
    def obtener_tipo(self) -> str:
        return "Formación Complementaria"

    def obtener_descripcion(self) -> str:
        return "Curso corto para fortalecer competencias específicas."
