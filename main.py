from infraestructura.repositorio_memoria import RepositorioMemoria
from modelos.aprendiz import Aprendiz
from modelos.curso import Curso
from modelos.inscripcion import Inscripcion
from modelos.modalidad import (
    FormacionComplementaria,
    FormacionTitulada,
    ModalidadCurso,
)
from modelos.profesor import Profesor
from servicios.evaluador_academico import EvaluadorAcademico
from servicios.generador_informes import GeneradorInformesConsola
from servicios.gestion_academica import GestionAcademica


def crear_gestion_academica() -> GestionAcademica:
    repo_profesores = RepositorioMemoria[Profesor]()
    repo_aprendices = RepositorioMemoria[Aprendiz]()
    repo_cursos = RepositorioMemoria[Curso]()
    repo_inscripciones = RepositorioMemoria[Inscripcion]()
    evaluador = EvaluadorAcademico()
    generador_informes = GeneradorInformesConsola()

    return GestionAcademica(
        repo_profesores=repo_profesores,
        repo_aprendices=repo_aprendices,
        repo_cursos=repo_cursos,
        repo_inscripciones=repo_inscripciones,
        evaluador=evaluador,
        generador_informes=generador_informes,
    )


def cargar_datos_prueba(servicio: GestionAcademica) -> int:
    """Carga un conjunto de datos de prueba en memoria para explorar el sistema."""
    elementos_cargados = 0

    profesores = [
        Profesor(
            "Ana María Gómez",
            "1001",
            36,
            "Ingeniera de Sistemas",
            "PROF-01",
            "Arquitectura de Software",
        ),
        Profesor(
            "Carlos Eduardo Ruiz",
            "1002",
            42,
            "Ingeniero Electrónico",
            "PROF-02",
            "Bases de Datos y Cloud",
        ),
    ]
    for profesor in profesores:
        try:
            servicio.registrar_profesor(profesor)
            elementos_cargados += 1
        except ValueError:
            pass

    aprendices = [
        Aprendiz("Luis Felipe Pérez", "2001", 20, "luis.perez@correo.com | 3001112233"),
        Aprendiz("María Fernanda Torres", "2002", 22, "maria.torres@correo.com | 3102223344"),
        Aprendiz("Santiago Morales", "2003", 19, "santiago.m@correo.com | 3203334455"),
    ]
    for aprendiz in aprendices:
        try:
            servicio.registrar_aprendiz(aprendiz)
            elementos_cargados += 1
        except ValueError:
            pass

    cursos = [
        Curso(
            "CUR-01",
            "Análisis y Desarrollo de Software",
            "Programa técnico-tecnológico en ingeniería de software.",
            3984,
            FormacionTitulada(),
        ),
        Curso(
            "CUR-02",
            "Python Aplicado con SOLID",
            "Curso práctico de diseño orientado a objetos y arquitectura limpia.",
            48,
            FormacionComplementaria(),
        ),
        Curso(
            "CUR-03",
            "Administración de Bases de Datos",
            "Modelado relacional, consultas SQL y optimización.",
            60,
            FormacionComplementaria(),
        ),
    ]
    for curso in cursos:
        try:
            servicio.registrar_curso(curso)
            elementos_cargados += 1
        except ValueError:
            pass

    asignaciones = [
        ("CUR-01", "1001"),
        ("CUR-02", "1001"),
        ("CUR-03", "1002"),
    ]
    for codigo_curso, doc_profesor in asignaciones:
        try:
            servicio.asignar_profesor_a_curso(codigo_curso, doc_profesor)
        except ValueError:
            pass

    inscripciones_notas: list[tuple[str, str, list[tuple[str, float]]]] = [
        ("2001", "CUR-01", [("Taller 1", 4.2), ("Parcial 1", 3.8), ("Proyecto Final", 4.5)]),
        ("2002", "CUR-01", [("Taller 1", 2.5), ("Parcial 1", 2.8), ("Proyecto Final", 2.9)]),
        ("2003", "CUR-01", [("Taller 1", 4.0), ("Parcial 1", 3.5)]),
        ("2001", "CUR-02", [("Práctica SOLID", 3.0), ("Quiz POO", 3.0), ("Entrega Final", 3.0)]),
        ("2002", "CUR-03", [("Modelo ER", 4.6), ("Consultas SQL", 4.4), ("Evaluación", 4.8)]),
    ]
    for doc_aprendiz, codigo_curso, notas in inscripciones_notas:
        try:
            servicio.inscribir_aprendiz(doc_aprendiz, codigo_curso)
            elementos_cargados += 1
            for descripcion, valor in notas:
                servicio.registrar_calificacion(doc_aprendiz, codigo_curso, descripcion, valor)
        except ValueError:
            pass

    return elementos_cargados


def _leer_entero(mensaje: str) -> int:
    """Solicita un número entero al usuario hasta recibir un valor válido."""
    while True:
        entrada = input(mensaje).strip()
        try:
            return int(entrada)
        except ValueError:
            print("Error: ingrese un número entero válido.")


def _leer_flotante(mensaje: str) -> float:
    """Solicita un número decimal al usuario hasta recibir un valor válido."""
    while True:
        entrada = input(mensaje).strip().replace(",", ".")
        try:
            return float(entrada)
        except ValueError:
            print("Error: ingrese un valor numérico válido (ej. 4.5).")


def _seleccionar_modalidad() -> ModalidadCurso:
    """Permite seleccionar una modalidad de curso extensible mediante OCP."""
    modalidades: dict[str, ModalidadCurso] = {
        "1": FormacionTitulada(),
        "2": FormacionComplementaria(),
    }
    while True:
        print("Seleccione la modalidad del curso:")
        for clave, modalidad in modalidades.items():
            print(
                f"  {clave}. {modalidad.obtener_tipo()} - {modalidad.obtener_descripcion()}"
            )
        opcion = input("Opción de modalidad: ").strip()
        if opcion in modalidades:
            return modalidades[opcion]
        print("Opción de modalidad inválida. Intente nuevamente.")


def _registrar_profesor(servicio: GestionAcademica) -> None:
    """Flujo de consola para registrar un nuevo profesor."""
    print("\n--- Registrar Profesor ---")
    nombre = input("Nombre completo: ")
    documento = input("Documento de identidad: ")
    edad = _leer_entero("Edad: ")
    profesion = input("Profesión: ")
    codigo = input("Código institucional: ")
    especialidad = input("Especialidad: ")

    try:
        profesor = Profesor(
            nombre=nombre,
            documento=documento,
            edad=edad,
            profesion=profesion,
            codigo=codigo,
            especialidad=especialidad,
        )
        servicio.registrar_profesor(profesor)
        print(f"Profesor registrado exitosamente: {profesor.mostrar_informacion()}")
    except (ValueError, TypeError) as error:
        print(f"No se pudo registrar el profesor: {error}")


def _listar_profesores(servicio: GestionAcademica) -> None:
    """Flujo de consola para mostrar todos los profesores registrados."""
    print("\n--- Listado de Profesores ---")
    profesores = servicio.listar_profesores()
    if not profesores:
        print("No hay profesores registrados.")
        return

    for indice, profesor in enumerate(profesores, start=1):
        print(f"{indice}. {profesor.mostrar_informacion()}")


def _buscar_profesor(servicio: GestionAcademica) -> None:
    """Flujo de consola para buscar un profesor por documento."""
    print("\n--- Buscar Profesor por Documento ---")
    documento = input("Ingrese el documento a buscar: ")
    try:
        profesor = servicio.buscar_profesor_por_documento(documento)
    except ValueError as error:
        print(f"Error de búsqueda: {error}")
        return

    if profesor is None:
        print(f"No se encontró ningún profesor con el documento '{documento.strip()}'.")
    else:
        print(profesor.mostrar_informacion())


def _registrar_aprendiz(servicio: GestionAcademica) -> None:
    """Flujo de consola para registrar un nuevo aprendiz."""
    print("\n--- Registrar Aprendiz ---")
    nombre = input("Nombre completo: ")
    documento = input("Documento de identidad: ")
    edad = _leer_entero("Edad: ")
    datos_contacto = input("Datos de contacto (correo/teléfono): ")

    try:
        aprendiz = Aprendiz(
            nombre=nombre,
            documento=documento,
            edad=edad,
            datos_contacto=datos_contacto,
        )
        servicio.registrar_aprendiz(aprendiz)
        print(f"Aprendiz registrado exitosamente: {aprendiz.mostrar_informacion()}")
    except (ValueError, TypeError) as error:
        print(f"No se pudo registrar el aprendiz: {error}")


def _listar_aprendices(servicio: GestionAcademica) -> None:
    """Flujo de consola para mostrar todos los aprendices registrados."""
    print("\n--- Listado de Aprendices ---")
    aprendices = servicio.listar_aprendices()
    if not aprendices:
        print("No hay aprendices registrados.")
        return

    for indice, aprendiz in enumerate(aprendices, start=1):
        print(f"{indice}. {aprendiz.mostrar_informacion()}")


def _buscar_aprendiz(servicio: GestionAcademica) -> None:
    """Flujo de consola para buscar un aprendiz por documento."""
    print("\n--- Buscar Aprendiz por Documento ---")
    documento = input("Ingrese el documento a buscar: ")
    try:
        aprendiz = servicio.buscar_aprendiz_por_documento(documento)
    except ValueError as error:
        print(f"Error de búsqueda: {error}")
        return

    if aprendiz is None:
        print(f"No se encontró ningún aprendiz con el documento '{documento.strip()}'.")
    else:
        print(aprendiz.mostrar_informacion())


def _registrar_curso(servicio: GestionAcademica) -> None:
    """Flujo de consola para registrar un nuevo curso."""
    print("\n--- Registrar Curso ---")
    codigo = input("Código del curso: ")
    nombre = input("Nombre del curso: ")
    descripcion = input("Descripción: ")
    duracion_horas = _leer_entero("Duración en horas: ")
    modalidad = _seleccionar_modalidad()

    try:
        curso = Curso(
            codigo=codigo,
            nombre=nombre,
            descripcion=descripcion,
            duracion_horas=duracion_horas,
            modalidad=modalidad,
        )
        servicio.registrar_curso(curso)
        print(f"Curso registrado exitosamente: {curso.mostrar_informacion()}")
    except (ValueError, TypeError) as error:
        print(f"No se pudo registrar el curso: {error}")


def _asignar_profesor_a_curso(servicio: GestionAcademica) -> None:
    """Flujo de consola para asignar un profesor a un curso existente."""
    print("\n--- Asignar Profesor a Curso ---")
    codigo_curso = input("Código del curso: ")
    documento_profesor = input("Documento del profesor: ")

    try:
        curso = servicio.asignar_profesor_a_curso(codigo_curso, documento_profesor)
        print(f"Asignación realizada exitosamente: {curso.mostrar_informacion()}")
    except ValueError as error:
        print(f"No se pudo asignar el profesor: {error}")


def _listar_cursos(servicio: GestionAcademica) -> None:
    """Flujo de consola para listar todos los cursos registrados."""
    print("\n--- Listado de Cursos ---")
    cursos = servicio.listar_cursos()
    if not cursos:
        print("No hay cursos registrados.")
        return

    for indice, curso in enumerate(cursos, start=1):
        print(f"{indice}. {curso.mostrar_informacion()}")


def _buscar_curso(servicio: GestionAcademica) -> None:
    """Flujo de consola para buscar un curso por su código."""
    print("\n--- Buscar Curso por Código ---")
    codigo = input("Ingrese el código del curso: ")
    try:
        curso = servicio.buscar_curso_por_codigo(codigo)
    except ValueError as error:
        print(f"Error de búsqueda: {error}")
        return

    if curso is None:
        print(f"No se encontró ningún curso con el código '{codigo.strip()}'.")
    else:
        print(curso.mostrar_informacion())


def _listar_cursos_de_profesor(servicio: GestionAcademica) -> None:
    """Flujo de consola para consultar los cursos asignados a un profesor."""
    print("\n--- Cursos Asignados a un Profesor ---")
    documento = input("Ingrese el documento del profesor: ")
    try:
        cursos = servicio.obtener_cursos_de_profesor(documento)
    except ValueError as error:
        print(f"Error de consulta: {error}")
        return

    if not cursos:
        print("El profesor no tiene cursos asignados actualmente.")
        return

    for indice, curso in enumerate(cursos, start=1):
        print(f"{indice}. {curso.mostrar_informacion()}")


def _inscribir_aprendiz_en_curso(servicio: GestionAcademica) -> None:
    """Flujo de consola para inscribir un aprendiz en un curso."""
    print("\n--- Inscribir Aprendiz en Curso ---")
    documento_aprendiz = input("Documento del aprendiz: ")
    codigo_curso = input("Código del curso: ")

    try:
        inscripcion = servicio.inscribir_aprendiz(documento_aprendiz, codigo_curso)
        print(f"Inscripción registrada exitosamente: {inscripcion.mostrar_informacion()}")
    except (ValueError, TypeError) as error:
        print(f"No se pudo realizar la inscripción: {error}")


def _consultar_cursos_de_aprendiz(servicio: GestionAcademica) -> None:
    """Flujo de consola para consultar los cursos de un aprendiz."""
    print("\n--- Cursos de un Aprendiz ---")
    documento_aprendiz = input("Ingrese el documento del aprendiz: ")
    try:
        cursos = servicio.obtener_cursos_de_aprendiz(documento_aprendiz)
    except ValueError as error:
        print(f"Error de consulta: {error}")
        return

    if not cursos:
        print("El aprendiz no está inscrito en ningún curso.")
        return

    for indice, curso in enumerate(cursos, start=1):
        print(f"{indice}. {curso.mostrar_informacion()}")


def _consultar_aprendices_de_curso(servicio: GestionAcademica) -> None:
    """Flujo de consola para consultar los aprendices inscritos en un curso."""
    print("\n--- Aprendices Inscritos en un Curso ---")
    codigo_curso = input("Ingrese el código del curso: ")
    try:
        aprendices = servicio.obtener_aprendices_de_curso(codigo_curso)
    except ValueError as error:
        print(f"Error de consulta: {error}")
        return

    if not aprendices:
        print("El curso no tiene aprendices inscritos.")
        return

    for indice, aprendiz in enumerate(aprendices, start=1):
        print(f"{indice}. {aprendiz.mostrar_informacion()}")


def _registrar_calificaciones(
    servicio: GestionAcademica,
    documento_profesor: str | None = None,
) -> None:
    """Registra una o varias calificaciones (3+) para un aprendiz en un curso."""
    print("\n--- Registrar Calificaciones ---")
    codigo_curso = input("Código del curso: ")
    documento_aprendiz = input("Documento del aprendiz: ")
    cantidad = _leer_entero("¿Cuántas calificaciones desea registrar? ")
    if cantidad <= 0:
        print("Debe registrar al menos 1 calificación.")
        return

    for numero in range(1, cantidad + 1):
        print(f"\nCalificación #{numero}:")
        descripcion = input("  Descripción (ej. Parcial 1, Taller): ")
        valor = _leer_flotante("  Nota (0.0 a 5.0): ")
        try:
            if documento_profesor is None:
                calificacion = servicio.registrar_calificacion(
                    documento_aprendiz, codigo_curso, descripcion, valor
                )
            else:
                calificacion = servicio.registrar_calificacion_profesor(
                    documento_profesor, documento_aprendiz, codigo_curso, descripcion, valor
                )
            print(f"  Registrada: {calificacion.mostrar_informacion()}")
        except (ValueError, TypeError, PermissionError) as error:
            print(f"  Error al registrar calificación: {error}")
            if isinstance(error, PermissionError):
                return


def _modificar_calificacion(
    servicio: GestionAcademica,
    documento_profesor: str | None = None,
) -> None:
    """Modifica una calificación existente mostrando el listado numerado."""
    print("\n--- Modificar Calificación ---")
    codigo_curso = input("Código del curso: ")
    documento_aprendiz = input("Documento del aprendiz: ")

    try:
        if documento_profesor is not None:
            servicio.validar_profesor_en_curso(documento_profesor, codigo_curso)
        inscripcion = servicio.obtener_inscripcion(documento_aprendiz, codigo_curso)
    except (ValueError, PermissionError) as error:
        print(f"No se pudo acceder a las calificaciones: {error}")
        return

    if inscripcion is None:
        print("No se encontró inscripción para el aprendiz y curso indicados.")
        return
    if not inscripcion.calificaciones:
        print("La inscripción no tiene calificaciones registradas.")
        return

    print("Calificaciones actuales:")
    for numero, calificacion in enumerate(inscripcion.calificaciones, start=1):
        print(f"  {numero}. {calificacion.mostrar_informacion()}")

    seleccion = _leer_entero("Seleccione el número de la calificación a modificar: ")
    nuevo_valor = _leer_flotante("Nueva nota (0.0 a 5.0): ")
    nueva_descripcion_input = input(
        "Nueva descripción (deje vacío para conservar la actual): "
    ).strip()
    nueva_descripcion = nueva_descripcion_input if nueva_descripcion_input else None

    try:
        if documento_profesor is None:
            actualizada = servicio.modificar_calificacion(
                documento_aprendiz,
                codigo_curso,
                seleccion - 1,
                nuevo_valor,
                nueva_descripcion,
            )
        else:
            actualizada = servicio.modificar_calificacion_profesor(
                documento_profesor,
                documento_aprendiz,
                codigo_curso,
                seleccion - 1,
                nuevo_valor,
                nueva_descripcion,
            )
        print(f"Calificación actualizada: {actualizada.mostrar_informacion()}")
    except (ValueError, TypeError, IndexError, PermissionError) as error:
        print(f"No se pudo modificar la calificación: {error}")


def _consultar_rendimiento(servicio: GestionAcademica) -> None:
    """Consulta promedio y estado de rendimiento académico."""
    print("\n--- Consultar Promedio y Estado ---")
    documento_aprendiz = input("Documento del aprendiz: ")
    codigo_curso = input("Código del curso: ")

    try:
        resultado = servicio.consultar_rendimiento_aprendiz_en_curso(
            documento_aprendiz, codigo_curso
        )
    except ValueError as error:
        print(f"Error de consulta: {error}")
        return

    print(
        f"Calificaciones registradas: {resultado.cantidad_calificaciones} | "
        f"Promedio: {resultado.promedio:.2f} | "
        f"Cumple mínimo (3): {'Sí' if resultado.cumple_minimo else 'No'} | "
        f"Estado: {resultado.estado}"
    )


def _generar_informe_curso(servicio: GestionAcademica) -> None:
    """Muestra en consola el informe académico de un curso."""
    codigo_curso = input("Ingrese el código del curso: ")
    try:
        print("\n" + servicio.generar_informe_curso(codigo_curso))
    except ValueError as error:
        print(f"No se pudo generar el informe: {error}")


def _generar_informe_aprendiz(servicio: GestionAcademica) -> None:
    """Muestra en consola el informe académico de un aprendiz."""
    documento_aprendiz = input("Ingrese el documento del aprendiz: ")
    try:
        print("\n" + servicio.generar_informe_aprendiz(documento_aprendiz))
    except ValueError as error:
        print(f"No se pudo generar el informe: {error}")


def _listar_personas_sistema(servicio: GestionAcademica) -> None:
    """Muestra todas las personas registradas aprovechando polimorfismo."""
    print("\n--- Todas las Personas del Sistema ---")
    personas = servicio.listar_personas_sistema()
    if not personas:
        print("No hay personas registradas en el sistema.")
        return

    for indice, persona in enumerate(personas, start=1):
        print(f"{indice}. {persona.mostrar_informacion()}")


def _portal_profesor(servicio: GestionAcademica) -> None:
    """Despliega el Portal del Profesor restringido exclusivamente a sus cursos asignados."""
    print("\n=== Acceso al Portal del Profesor ===")
    documento_profesor = input("Ingrese su documento de identidad: ").strip()
    try:
        profesor = servicio.buscar_profesor_por_documento(documento_profesor)
    except ValueError as error:
        print(f"Error de autenticación: {error}")
        return

    if profesor is None:
        print(f"No existe ningún profesor registrado con el documento '{documento_profesor}'.")
        return

    print(f"Bienvenido(a), {profesor.nombre} (Cód: {profesor.codigo}).")

    while True:
        print(f"\n=== Portal del Profesor ({profesor.nombre}) ===")
        print("1. Consultar mis cursos asignados")
        print("2. Ver aprendices inscritos en uno de mis cursos")
        print("3. Registrar calificaciones en uno de mis cursos")
        print("4. Modificar calificación en uno de mis cursos")
        print("5. Consultar promedios de uno de mis cursos")
        print("6. Generar mi informe académico")
        print("0. Cerrar sesión del portal")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            cursos = servicio.obtener_cursos_de_profesor(profesor.documento)
            if not cursos:
                print("No tiene cursos asignados actualmente.")
            else:
                for indice, curso in enumerate(cursos, start=1):
                    print(f"{indice}. {curso.mostrar_informacion()}")
        elif opcion == "2":
            codigo_curso = input("Ingrese el código de uno de sus cursos: ")
            try:
                aprendices = servicio.obtener_aprendices_de_curso_profesor(
                    profesor.documento, codigo_curso
                )
            except (ValueError, PermissionError) as error:
                print(f"Error: {error}")
                continue
            if not aprendices:
                print("Este curso no tiene aprendices inscritos.")
            else:
                for indice, aprendiz in enumerate(aprendices, start=1):
                    print(f"{indice}. {aprendiz.mostrar_informacion()}")
        elif opcion == "3":
            _registrar_calificaciones(servicio, documento_profesor=profesor.documento)
        elif opcion == "4":
            _modificar_calificacion(servicio, documento_profesor=profesor.documento)
        elif opcion == "5":
            codigo_curso = input("Ingrese el código de uno de sus cursos: ")
            try:
                rendimientos = servicio.consultar_rendimiento_curso_profesor(
                    profesor.documento, codigo_curso
                )
            except (ValueError, PermissionError) as error:
                print(f"Error: {error}")
                continue
            if not rendimientos:
                print("No hay aprendices inscritos en este curso.")
            else:
                for indice, (inscripcion, resultado) in enumerate(rendimientos, start=1):
                    print(
                        f"{indice}. {inscripcion.aprendiz.nombre} "
                        f"(Doc: {inscripcion.aprendiz.documento}) | "
                        f"Notas: {resultado.cantidad_calificaciones} | "
                        f"Promedio: {resultado.promedio:.2f} | "
                        f"Estado: {resultado.estado}"
                    )
        elif opcion == "6":
            print("\n" + servicio.generar_informe_profesor(profesor.documento))
        elif opcion == "0":
            print("Sesión del portal del profesor finalizada.")
            break
        else:
            print("Opción inválida. Intente nuevamente.")


def mostrar_menu_profesores(servicio: GestionAcademica) -> None:
    """Despliega el submenú de Gestión de Profesores."""
    while True:
        print("\n=== Gestión de Profesores ===")
        print("1. Registrar profesor")
        print("2. Listar profesores")
        print("3. Buscar profesor por documento")
        print("0. Volver al menú principal")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            _registrar_profesor(servicio)
        elif opcion == "2":
            _listar_profesores(servicio)
        elif opcion == "3":
            _buscar_profesor(servicio)
        elif opcion == "0":
            break
        else:
            print("Opción inválida. Intente nuevamente.")


def mostrar_menu_aprendices(servicio: GestionAcademica) -> None:
    """Despliega el submenú de Gestión de Aprendices."""
    while True:
        print("\n=== Gestión de Aprendices ===")
        print("1. Registrar aprendiz")
        print("2. Listar aprendices")
        print("3. Buscar aprendiz por documento")
        print("0. Volver al menú principal")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            _registrar_aprendiz(servicio)
        elif opcion == "2":
            _listar_aprendices(servicio)
        elif opcion == "3":
            _buscar_aprendiz(servicio)
        elif opcion == "0":
            break
        else:
            print("Opción inválida. Intente nuevamente.")


def mostrar_menu_cursos(servicio: GestionAcademica) -> None:
    """Despliega el submenú de Gestión de Cursos."""
    while True:
        print("\n=== Gestión de Cursos ===")
        print("1. Registrar curso")
        print("2. Asignar profesor a curso")
        print("3. Listar cursos")
        print("4. Buscar curso por código")
        print("5. Consultar cursos de un profesor")
        print("0. Volver al menú principal")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            _registrar_curso(servicio)
        elif opcion == "2":
            _asignar_profesor_a_curso(servicio)
        elif opcion == "3":
            _listar_cursos(servicio)
        elif opcion == "4":
            _buscar_curso(servicio)
        elif opcion == "5":
            _listar_cursos_de_profesor(servicio)
        elif opcion == "0":
            break
        else:
            print("Opción inválida. Intente nuevamente.")


def mostrar_menu_inscripciones(servicio: GestionAcademica) -> None:
    """Despliega el submenú de Gestión de Inscripciones."""
    while True:
        print("\n=== Gestión de Inscripciones ===")
        print("1. Inscribir aprendiz en curso")
        print("2. Consultar cursos de un aprendiz")
        print("3. Consultar aprendices inscritos en un curso")
        print("0. Volver al menú principal")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            _inscribir_aprendiz_en_curso(servicio)
        elif opcion == "2":
            _consultar_cursos_de_aprendiz(servicio)
        elif opcion == "3":
            _consultar_aprendices_de_curso(servicio)
        elif opcion == "0":
            break
        else:
            print("Opción inválida. Intente nuevamente.")


def mostrar_menu_calificaciones(servicio: GestionAcademica) -> None:
    """Despliega el submenú de Calificaciones y Rendimiento."""
    while True:
        print("\n=== Calificaciones y Rendimiento ===")
        print("1. Registrar calificaciones (3+ notas por inscripción)")
        print("2. Modificar calificación")
        print("3. Consultar promedio y estado académico")
        print("4. Generar informe académico por curso")
        print("5. Generar informe académico por aprendiz")
        print("0. Volver al menú principal")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            _registrar_calificaciones(servicio)
        elif opcion == "2":
            _modificar_calificacion(servicio)
        elif opcion == "3":
            _consultar_rendimiento(servicio)
        elif opcion == "4":
            _generar_informe_curso(servicio)
        elif opcion == "5":
            _generar_informe_aprendiz(servicio)
        elif opcion == "0":
            break
        else:
            print("Opción inválida. Intente nuevamente.")


def mostrar_menu_principal(servicio: GestionAcademica) -> None:
    """Despliega el menú principal de la aplicación."""
    while True:
        print("\n=== Sistema de Gestión Académica ===")
        print("1. Gestión de Profesores")
        print("2. Gestión de Aprendices")
        print("3. Gestión de Cursos")
        print("4. Gestión de Inscripciones")
        print("5. Calificaciones y Rendimiento")
        print("6. Portal del Profesor")
        print("7. Listar todas las personas del sistema")
        print("8. Cargar datos de prueba")
        print("0. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            mostrar_menu_profesores(servicio)
        elif opcion == "2":
            mostrar_menu_aprendices(servicio)
        elif opcion == "3":
            mostrar_menu_cursos(servicio)
        elif opcion == "4":
            mostrar_menu_inscripciones(servicio)
        elif opcion == "5":
            mostrar_menu_calificaciones(servicio)
        elif opcion == "6":
            _portal_profesor(servicio)
        elif opcion == "7":
            _listar_personas_sistema(servicio)
        elif opcion == "8":
            cargados = cargar_datos_prueba(servicio)
            if cargados > 0:
                print(
                    f"Datos de prueba cargados correctamente ({cargados} registros creados). "
                    "Profesores: 1001, 1002 | Aprendices: 2001, 2002, 2003 | Cursos: CUR-01, CUR-02, CUR-03."
                )
            else:
                print("Los datos de prueba ya se encontraban cargados en memoria.")
        elif opcion == "0":
            print("Saliendo del sistema. ¡Hasta pronto!")
            break
        else:
            print("Opción inválida. Intente nuevamente.")


def main() -> None:
    """Inicializa la aplicación e inicia el menú de consola."""
    servicio = crear_gestion_academica()
    try:
        mostrar_menu_principal(servicio)
    except (KeyboardInterrupt, EOFError):
        print("\nEjecución finalizada por el usuario.")


if __name__ == "__main__":
    main()
