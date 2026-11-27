from interfaces.evaluacion import IEvaluador, ResultadoEvaluacion
from modelos.calificacion import Calificacion


class EvaluadorAcademico(IEvaluador):
    MINIMO_CALIFICACIONES: int = 3
    NOTA_MINIMA_APROBACION: float = 3.0

    def __init__(
        self,
        minimo_calificaciones: int = MINIMO_CALIFICACIONES,
        nota_minima_aprobacion: float = NOTA_MINIMA_APROBACION,
    ) -> None:
        if isinstance(minimo_calificaciones, bool) or not isinstance(
            minimo_calificaciones, int
        ) or minimo_calificaciones <= 0:
            raise ValueError("El mínimo de calificaciones debe ser un entero positivo.")
        if isinstance(nota_minima_aprobacion, bool) or not isinstance(
            nota_minima_aprobacion, (int, float)
        ) or not (0.0 <= float(nota_minima_aprobacion) <= 5.0):
            raise ValueError("La nota mínima de aprobación debe estar entre 0.0 y 5.0.")

        self.__minimo_calificaciones: int = minimo_calificaciones
        self.__nota_minima_aprobacion: float = float(nota_minima_aprobacion)

    def calcular_promedio(self, calificaciones: list[Calificacion]) -> float:
        if not calificaciones:
            return 0.0
        total = sum(calificacion.valor for calificacion in calificaciones)
        return round(total / len(calificaciones), 2)

    def cumple_minimo_calificaciones(self, calificaciones: list[Calificacion]) -> bool:
        return len(calificaciones) >= self.__minimo_calificaciones

    def determinar_estado(self, calificaciones: list[Calificacion]) -> str:
        if not self.cumple_minimo_calificaciones(calificaciones):
            return "Pendiente"
        promedio = self.calcular_promedio(calificaciones)
        return "Aprobado" if promedio >= self.__nota_minima_aprobacion else "Reprobado"

    def evaluar(self, calificaciones: list[Calificacion]) -> ResultadoEvaluacion:
        promedio = self.calcular_promedio(calificaciones)
        cumple_minimo = self.cumple_minimo_calificaciones(calificaciones)
        estado = self.determinar_estado(calificaciones)
        return ResultadoEvaluacion(
            cantidad_calificaciones=len(calificaciones),
            promedio=promedio,
            cumple_minimo=cumple_minimo,
            estado=estado,
        )
