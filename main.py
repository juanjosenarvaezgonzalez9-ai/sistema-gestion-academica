from infraestructura.repositorio_memoria import RepositorioMemoria
from modelos.profesor import Profesor
from servicios.gestion_academica import GestionAcademica


def crear_gestion_academica() -> GestionAcademica:
    repo_profesores = RepositorioMemoria[Profesor]()
    return GestionAcademica(repo_profesores=repo_profesores)


def _leer_entero(mensaje: str) -> int:
    while True:
        entrada = input(mensaje).strip()
        try:
            return int(entrada)
        except ValueError:
            print("Error: ingrese un número entero válido.")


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


def mostrar_menu_profesores(servicio: GestionAcademica) -> None:
    while True:
        print("\n=== Sistema de Gestión Académica - Profesores ===")
        print("1. Registrar profesor")
        print("2. Listar profesores")
        print("3. Buscar profesor por documento")
        print("0. Salir")

        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            _registrar_profesor(servicio)
        elif opcion == "2":
            _listar_profesores(servicio)
        elif opcion == "3":
            _buscar_profesor(servicio)
        elif opcion == "0":
            print("Saliendo del sistema. ¡Hasta pronto!")
            break
        else:
            print("Opción inválida. Intente nuevamente.")


def main() -> None:
    servicio = crear_gestion_academica()
    try:
        mostrar_menu_profesores(servicio)
    except (KeyboardInterrupt, EOFError):
        print("\nEjecución finalizada por el usuario.")


if __name__ == "__main__":
    main()
