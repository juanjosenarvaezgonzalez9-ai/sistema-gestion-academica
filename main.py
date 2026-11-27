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
from servicios.gestion_academica import GestionAcademica


def crear_gestion_academica() -> GestionAcademica:
    repo_profesores = RepositorioMemoria[Profesor]()
    repo_aprendices = RepositorioMemoria[Aprendiz]()
    repo_cursos = RepositorioMemoria[Curso]()
    repo_inscripciones = RepositorioMemoria[Inscripcion]()
    return GestionAcademica(
        repo_profesores=repo_profesores,
        repo_aprendices=repo_aprendices,
        repo_cursos=repo_cursos,
        repo_inscripciones=repo_inscripciones,
    )


def _leer_entero(mensaje: str) -> int:
    while True:
        entrada = input(mensaje).strip()
        try:
            return int(entrada)
        except ValueError:
            print("Error: ingrese un número entero válido.")


def _seleccionar_modalidad() -> ModalidadCurso:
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
    print("\n--- Listado de Profesores ---")
    profesores = servicio.listar_profesores()
    if not profesores:
        print("No hay profesores registrados.")
        return

    for indice, profesor in enumerate(profesores, start=1):
        print(f"{indice}. {profesor.mostrar_informacion()}")


def _buscar_profesor(servicio: GestionAcademica) -> None:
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
    print("\n--- Listado de Aprendices ---")
    aprendices = servicio.listar_aprendices()
    if not aprendices:
        print("No hay aprendices registrados.")
        return

    for indice, aprendiz in enumerate(aprendices, start=1):
        print(f"{indice}. {aprendiz.mostrar_informacion()}")


def _buscar_aprendiz(servicio: GestionAcademica) -> None:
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
    print("\n--- Asignar Profesor a Curso ---")
    codigo_curso = input("Código del curso: ")
    documento_profesor = input("Documento del profesor: ")

    try:
        curso = servicio.asignar_profesor_a_curso(codigo_curso, documento_profesor)
        print(f"Asignación realizada exitosamente: {curso.mostrar_informacion()}")
    except ValueError as error:
        print(f"No se pudo asignar el profesor: {error}")


def _listar_cursos(servicio: GestionAcademica) -> None:
    print("\n--- Listado de Cursos ---")
    cursos = servicio.listar_cursos()
    if not cursos:
        print("No hay cursos registrados.")
        return

    for indice, curso in enumerate(cursos, start=1):
        print(f"{indice}. {curso.mostrar_informacion()}")


def _buscar_curso(servicio: GestionAcademica) -> None:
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
    print("\n--- Inscribir Aprendiz en Curso ---")
    documento_aprendiz = input("Documento del aprendiz: ")
    codigo_curso = input("Código del curso: ")

    try:
        inscripcion = servicio.inscribir_aprendiz(documento_aprendiz, codigo_curso)
        print(f"Inscripción registrada exitosamente: {inscripcion.mostrar_informacion()}")
    except (ValueError, TypeError) as error:
        print(f"No se pudo realizar la inscripción: {error}")


def _consultar_cursos_de_aprendiz(servicio: GestionAcademica) -> None:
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


def _listar_personas_sistema(servicio: GestionAcademica) -> None:
    print("\n--- Todas las Personas del Sistema ---")
    personas = servicio.listar_personas_sistema()
    if not personas:
        print("No hay personas registradas en el sistema.")
        return

    for indice, persona in enumerate(personas, start=1):
        print(f"{indice}. {persona.mostrar_informacion()}")


def mostrar_menu_profesores(servicio: GestionAcademica) -> None:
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


def mostrar_menu_principal(servicio: GestionAcademica) -> None:
    while True:
        print("\n=== Sistema de Gestión Académica ===")
        print("1. Gestión de Profesores")
        print("2. Gestión de Aprendices")
        print("3. Gestión de Cursos")
        print("4. Gestión de Inscripciones")
        print("5. Listar todas las personas del sistema")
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
            _listar_personas_sistema(servicio)
        elif opcion == "0":
            print("Saliendo del sistema. ¡Hasta pronto!")
            break
        else:
            print("Opción inválida. Intente nuevamente.")


def main() -> None:
    servicio = crear_gestion_academica()
    try:
        mostrar_menu_principal(servicio)
    except (KeyboardInterrupt, EOFError):
        print("\nEjecución finalizada por el usuario.")


if __name__ == "__main__":
    main()
