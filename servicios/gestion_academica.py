from typing import Optional

from interfaces.repositorios import IRepositorio
from modelos.aprendiz import Aprendiz
from modelos.persona import Persona
from modelos.profesor import Profesor


class GestionAcademica:
    def __init__(
        self,
        repo_profesores: IRepositorio[Profesor],
        repo_aprendices: IRepositorio[Aprendiz],
    ) -> None:
        self.__repo_profesores: IRepositorio[Profesor] = repo_profesores
        self.__repo_aprendices: IRepositorio[Aprendiz] = repo_aprendices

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

    def registrar_aprendiz(self, aprendiz: Aprendiz) -> Aprendiz:
        if not isinstance(aprendiz, Aprendiz):
            raise TypeError("Se esperaba una instancia de Aprendiz.")

        if self.__repo_aprendices.existe(aprendiz.documento):
            raise ValueError(
                f"Ya existe un aprendiz registrado con el documento '{aprendiz.documento}'."
            )

        self.__repo_aprendices.guardar(aprendiz.documento, aprendiz)
        return aprendiz

    def listar_aprendices(self) -> list[Aprendiz]:
        return self.__repo_aprendices.listar_todos()

    def buscar_aprendiz_por_documento(self, documento: str) -> Optional[Aprendiz]:
        if not isinstance(documento, str) or not documento.strip():
            raise ValueError("El documento de búsqueda debe ser una cadena no vacía.")
        return self.__repo_aprendices.obtener_por_id(documento.strip())

    def listar_personas_sistema(self) -> list[Persona]:
        personas: list[Persona] = []
        personas.extend(self.__repo_profesores.listar_todos())
        personas.extend(self.__repo_aprendices.listar_todos())
        return personas
