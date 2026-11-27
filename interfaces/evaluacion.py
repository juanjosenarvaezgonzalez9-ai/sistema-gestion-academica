from abc import ABC, abstractmethod
from dataclasses import dataclass

from modelos.calificacion import Calificacion


@dataclass(frozen=True)
class ResultadoEvaluacion:
    cantidad_calificaciones: int
    promedio: float
    cumple_minimo: bool
    estado: str


class IEvaluador(ABC):
    @abstractmethod
    def calcular_promedio(self, calificaciones: list[Calificacion]) -> float:
        pass

    @abstractmethod
    def cumple_minimo_calificaciones(self, calificaciones: list[Calificacion]) -> bool:
        pass

    @abstractmethod
    def determinar_estado(self, calificaciones: list[Calificacion]) -> str:
        pass

    @abstractmethod
    def evaluar(self, calificaciones: list[Calificacion]) -> ResultadoEvaluacion:
        pass
