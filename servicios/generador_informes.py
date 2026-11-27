from interfaces.evaluacion import IEvaluador
from interfaces.reportes import IGeneradorInforme
from modelos.aprendiz import Aprendiz
from modelos.curso import Curso
from modelos.inscripcion import Inscripcion
from modelos.profesor import Profesor


class GeneradorInformesConsola(IGeneradorInforme):

    @staticmethod
    def _formatear_notas(inscripcion: Inscripcion) -> str:
        if not inscripcion.calificaciones:
            return "Sin calificaciones"
        return ", ".join(
            f"{c.descripcion} ({c.valor:.2f})" for c in inscripcion.calificaciones
        )

    def generar_informe_curso(
        self,
        curso: Curso,
        inscripciones: list[Inscripcion],
        evaluador: IEvaluador,
    ) -> str:
        profesor_texto = (
            f"{curso.profesor.nombre} ({curso.profesor.codigo})"
            if curso.profesor is not None
            else "Sin asignar"
        )
        lineas = [
            "=" * 68,
            f"INFORME ACADÉMICO DE CURSO: {curso.nombre} ({curso.codigo})",
            f"Modalidad: {curso.modalidad.obtener_tipo()} | Duración: {curso.duracion_horas} h",
            f"Profesor: {profesor_texto}",
            "-" * 68,
        ]

        if not inscripciones:
            lineas.append("No hay aprendices inscritos en este curso.")
            lineas.append("=" * 68)
            return "\n".join(lineas)

        aprobados = 0
        reprobados = 0
        pendientes = 0
        promedios_evaluados: list[float] = []

        for indice, inscripcion in enumerate(inscripciones, start=1):
            resultado = evaluador.evaluar(inscripcion.calificaciones)
            if resultado.estado == "Aprobado":
                aprobados += 1
            elif resultado.estado == "Reprobado":
                reprobados += 1
            else:
                pendientes += 1

            if resultado.cantidad_calificaciones > 0:
                promedios_evaluados.append(resultado.promedio)

            lineas.append(
                f"{indice}. {inscripcion.aprendiz.nombre} (Doc: {inscripcion.aprendiz.documento}) | "
                f"Notas ({resultado.cantidad_calificaciones}): {self._formatear_notas(inscripcion)} | "
                f"Promedio: {resultado.promedio:.2f} | Estado: {resultado.estado}"
            )

        promedio_general = (
            round(sum(promedios_evaluados) / len(promedios_evaluados), 2)
            if promedios_evaluados
            else 0.0
        )
        lineas.extend(
            [
                "-" * 68,
                (
                    f"Resumen -> Total inscritos: {len(inscripciones)} | "
                    f"Aprobados: {aprobados} | Reprobados: {reprobados} | "
                    f"Pendientes (<3 notas): {pendientes} | "
                    f"Promedio general del curso: {promedio_general:.2f}"
                ),
                "=" * 68,
            ]
        )
        return "\n".join(lineas)

    def generar_informe_aprendiz(
        self,
        aprendiz: Aprendiz,
        inscripciones: list[Inscripcion],
        evaluador: IEvaluador,
    ) -> str:
        lineas = [
            "=" * 68,
            f"INFORME ACADÉMICO DE APRENDIZ: {aprendiz.nombre} (Doc: {aprendiz.documento})",
            f"Edad: {aprendiz.edad} | Contacto: {aprendiz.datos_contacto}",
            "-" * 68,
        ]

        if not inscripciones:
            lineas.append("El aprendiz no registra inscripciones en cursos.")
            lineas.append("=" * 68)
            return "\n".join(lineas)

        promedios_cursos: list[float] = []
        for indice, inscripcion in enumerate(inscripciones, start=1):
            resultado = evaluador.evaluar(inscripcion.calificaciones)
            if resultado.cantidad_calificaciones > 0:
                promedios_cursos.append(resultado.promedio)

            lineas.append(
                f"{indice}. {inscripcion.curso.nombre} ({inscripcion.curso.codigo}) "
                f"[{inscripcion.curso.modalidad.obtener_tipo()}] | "
                f"Inscripción: {inscripcion.estado} ({inscripcion.fecha_inscripcion})"
            )
            lineas.append(
                f"   Notas ({resultado.cantidad_calificaciones}): {self._formatear_notas(inscripcion)}"
            )
            lineas.append(
                f"   Promedio: {resultado.promedio:.2f} | Estado académico: {resultado.estado}"
            )

        promedio_global = (
            round(sum(promedios_cursos) / len(promedios_cursos), 2)
            if promedios_cursos
            else 0.0
        )
        lineas.extend(
            [
                "-" * 68,
                f"Total cursos inscritos: {len(inscripciones)} | Promedio global: {promedio_global:.2f}",
                "=" * 68,
            ]
        )
        return "\n".join(lineas)

    def generar_informe_profesor(
        self,
        profesor: Profesor,
        cursos: list[Curso],
        inscripciones_por_curso: dict[str, list[Inscripcion]],
        evaluador: IEvaluador,
    ) -> str:
        lineas = [
            "=" * 68,
            f"INFORME ACADÉMICO DE PROFESOR: {profesor.nombre} (Cód: {profesor.codigo})",
            f"Documento: {profesor.documento} | Profesión: {profesor.profesion} | Especialidad: {profesor.especialidad}",
            "-" * 68,
        ]

        if not cursos:
            lineas.append("El profesor no tiene cursos asignados actualmente.")
            lineas.append("=" * 68)
            return "\n".join(lineas)

        total_aprendices = 0
        for indice, curso in enumerate(cursos, start=1):
            inscripciones = inscripciones_por_curso.get(curso.codigo, [])
            total_aprendices += len(inscripciones)
            aprobados = 0
            reprobados = 0
            pendientes = 0
            promedios: list[float] = []

            for inscripcion in inscripciones:
                resultado = evaluador.evaluar(inscripcion.calificaciones)
                if resultado.estado == "Aprobado":
                    aprobados += 1
                elif resultado.estado == "Reprobado":
                    reprobados += 1
                else:
                    pendientes += 1
                if resultado.cantidad_calificaciones > 0:
                    promedios.append(resultado.promedio)

            promedio_curso = (
                round(sum(promedios) / len(promedios), 2) if promedios else 0.0
            )
            lineas.append(
                f"{indice}. {curso.nombre} ({curso.codigo}) [{curso.modalidad.obtener_tipo()}] | "
                f"Inscritos: {len(inscripciones)} | Aprobados: {aprobados} | "
                f"Reprobados: {reprobados} | Pendientes: {pendientes} | "
                f"Promedio curso: {promedio_curso:.2f}"
            )

        lineas.extend(
            [
                "-" * 68,
                f"Resumen -> Cursos asignados: {len(cursos)} | Total inscripciones a cargo: {total_aprendices}",
                "=" * 68,
            ]
        )
        return "\n".join(lineas)
