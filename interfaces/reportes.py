from abc import ABC, abstractmethod

from interfaces.evaluacion import IEvaluador
from modelos.aprendiz import Aprendiz
from modelos.curso import Curso
from modelos.inscripcion import Inscripcion
from modelos.profesor import Profesor


class IGeneradorInforme(ABC):
    @abstractmethod
    def generar_informe_curso(
        self,
        curso: Curso,
        inscripciones: list[Inscripcion],
        evaluador: IEvaluador,
    ) -> str:
        pass

    @abstractmethod
    def generar_informe_aprendiz(
        self,
        aprendiz: Aprendiz,
        inscripciones: list[Inscripcion],
        evaluador: IEvaluador,
    ) -> str:
        pass

    @abstractmethod
    def generar_informe_profesor(
        self,
        profesor: Profesor,
        cursos: list[Curso],
        inscripciones_por_curso: dict[str, list[Inscripcion]],
        evaluador: IEvaluador,
    ) -> str:
        pass
