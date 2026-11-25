from typing import Optional

from interfaces.repositorios import IRepositorio
from modelos.profesor import Profesor


class GestionAcademica:
    def __init__(self, repo_profesores: IRepositorio[Profesor]) -> None:
        self.__repo_profesores: IRepositorio[Profesor] = repo_profesores

    def registrar_profesor(self, profesor: Profesor) -> Profesor:
        if not isinstance(profesor, Profesor):
            raise TypeError("Se esperaba una instancia de Profesor.")

        if self.__repo_profesores.existe(profesor.documento):
            raise ValueError(
                f"Ya existe un profesor registrado con el documento '{profesor.documento}'."
            )

        codigo_normalizado = profesor.codigo.casefold()
        for existente in self.__repo_profesores.listar_todos():
            if existente.codigo.casefold() == codigo_normalizado:
                raise ValueError(
                    f"Ya existe un profesor registrado con el código '{profesor.codigo}'."
                )

        self.__repo_profesores.guardar(profesor.documento, profesor)
        return profesor

    def listar_profesores(self) -> list[Profesor]:
        return self.__repo_profesores.listar_todos()

    def buscar_profesor_por_documento(self, documento: str) -> Optional[Profesor]:
        if not isinstance(documento, str) or not documento.strip():
            raise ValueError("El documento de búsqueda debe ser una cadena no vacía.")
        return self.__repo_profesores.obtener_por_id(documento.strip())
