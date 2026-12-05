from decimal import Decimal, ROUND_HALF_UP
from .models import Aprendiz, Curso, Inscripcion, Profesor

MINIMO_CALIFICACIONES = 3
NOTA_APROBACION = Decimal("3.00")


def evaluar_inscripcion(inscripcion: Inscripcion) -> dict:
    calificaciones = list(inscripcion.calificaciones.all())
    cantidad = len(calificaciones)
    cumple_minimo = cantidad >= MINIMO_CALIFICACIONES

    if cantidad == 0:
        promedio = Decimal("0.00")
    else:
        suma = sum((c.valor for c in calificaciones), Decimal("0.00"))
        promedio = (suma / Decimal(cantidad)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

    if not cumple_minimo:
        estado_academico = "Pendiente"
    elif promedio >= NOTA_APROBACION:
        estado_academico = "Aprobado"
    else:
        estado_academico = "Reprobado"

    return {
        "id_inscripcion": inscripcion.id_inscripcion,
        "estado_inscripcion": inscripcion.estado,
        "cantidad_calificaciones": cantidad,
        "promedio": float(promedio),
        "cumple_minimo": cumple_minimo,
        "estado_academico": estado_academico,
    }


def generar_informe_curso(curso: Curso) -> dict:
    inscripciones = (
        curso.inscripciones.select_related("aprendiz__persona")
        .prefetch_related("calificaciones")
        .all()
    )

    detalle = []
    aprobados = 0
    reprobados = 0
    pendientes = 0
    promedios_con_notas = []

    for ins in inscripciones:
        rendimiento = evaluar_inscripcion(ins)
        if rendimiento["estado_academico"] == "Aprobado":
            aprobados += 1
        elif rendimiento["estado_academico"] == "Reprobado":
            reprobados += 1
        else:
            pendientes += 1

        if rendimiento["cantidad_calificaciones"] > 0:
            promedios_con_notas.append(Decimal(str(rendimiento["promedio"])))

        detalle.append(
            {
                "id_inscripcion": ins.id_inscripcion,
                "id_aprendiz": ins.aprendiz_id,
                "documento_aprendiz": ins.aprendiz.persona.documento,
                "nombre_aprendiz": ins.aprendiz.persona.nombre,
                "estado_inscripcion": ins.estado,
                **{
                    k: v
                    for k, v in rendimiento.items()
                    if k not in ("id_inscripcion", "estado_inscripcion")
                },
            }
        )

    promedio_general = (
        float(
            (sum(promedios_con_notas, Decimal("0.00")) / Decimal(len(promedios_con_notas)))
            .quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        )
        if promedios_con_notas
        else 0.0
    )

    return {
        "curso": {
            "id_curso": curso.id_curso,
            "codigo": curso.codigo,
            "nombre": curso.nombre,
            "modalidad": curso.modalidad.nombre,
            "profesor": curso.profesor.persona.nombre if curso.profesor else None,
        },
        "resumen": {
            "total_inscritos": len(detalle),
            "aprobados": aprobados,
            "reprobados": reprobados,
            "pendientes": pendientes,
            "promedio_general": promedio_general,
        },
        "aprendices": detalle,
    }


def generar_informe_aprendiz(aprendiz: Aprendiz) -> dict:
    inscripciones = (
        aprendiz.inscripciones.select_related("curso__modalidad", "curso__profesor__persona")
        .prefetch_related("calificaciones")
        .all()
    )

    cursos = []
    aprobados = 0
    reprobados = 0
    pendientes = 0
    promedios_con_notas = []

    for ins in inscripciones:
        rendimiento = evaluar_inscripcion(ins)
        if rendimiento["estado_academico"] == "Aprobado":
            aprobados += 1
        elif rendimiento["estado_academico"] == "Reprobado":
            reprobados += 1
        else:
            pendientes += 1

        if rendimiento["cantidad_calificaciones"] > 0:
            promedios_con_notas.append(Decimal(str(rendimiento["promedio"])))

        cursos.append(
            {
                "id_inscripcion": ins.id_inscripcion,
                "id_curso": ins.curso_id,
                "codigo_curso": ins.curso.codigo,
                "nombre_curso": ins.curso.nombre,
                "modalidad": ins.curso.modalidad.nombre,
                "estado_inscripcion": ins.estado,
                **{
                    k: v
                    for k, v in rendimiento.items()
                    if k not in ("id_inscripcion", "estado_inscripcion")
                },
            }
        )

    promedio_general = (
        float(
            (sum(promedios_con_notas, Decimal("0.00")) / Decimal(len(promedios_con_notas)))
            .quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        )
        if promedios_con_notas
        else 0.0
    )

    return {
        "aprendiz": {
            "id_aprendiz": aprendiz.id_aprendiz,
            "documento": aprendiz.persona.documento,
            "nombre": aprendiz.persona.nombre,
            "correo_electronico": aprendiz.correo_electronico,
        },
        "resumen": {
            "total_cursos": len(cursos),
            "aprobados": aprobados,
            "reprobados": reprobados,
            "pendientes": pendientes,
            "promedio_general": promedio_general,
        },
        "cursos": cursos,
    }


def generar_informe_profesor(profesor: Profesor) -> dict:
    cursos = profesor.cursos.select_related("modalidad").all()
    informes_cursos = [generar_informe_curso(curso) for curso in cursos]

    return {
        "profesor": {
            "id_profesor": profesor.id_profesor,
            "codigo": profesor.codigo,
            "documento": profesor.persona.documento,
            "nombre": profesor.persona.nombre,
            "especialidad": profesor.especialidad,
        },
        "total_cursos_asignados": len(informes_cursos),
        "cursos": informes_cursos,
    }
