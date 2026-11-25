from typing import Optional, TypeVar

from interfaces.repositorios import IRepositorio

T = TypeVar("T")


class RepositorioMemoria(IRepositorio[T]):
    def __init__(self) -> None:
        self.__datos: dict[str, T] = {}

    @staticmethod
    def _validar_identificador(identificador: str) -> str:
        if not isinstance(identificador, str) or not identificador.strip():
            raise ValueError("El identificador debe ser una cadena de texto no vacía.")
        return identificador.strip()

    def obtener_por_id(self, identificador: str) -> Optional[T]:
        clave = self._validar_identificador(identificador)
        return self.__datos.get(clave)

    def listar_todos(self) -> list[T]:
        return list(self.__datos.values())

    def existe(self, identificador: str) -> bool:
        clave = self._validar_identificador(identificador)
        return clave in self.__datos

    def guardar(self, identificador: str, entidad: T) -> None:
        clave = self._validar_identificador(identificador)
        if clave in self.__datos:
            raise ValueError(f"Ya existe un registro con el identificador '{clave}'.")
        self.__datos[clave] = entidad

    def actualizar(self, identificador: str, entidad: T) -> None:
        clave = self._validar_identificador(identificador)
        if clave not in self.__datos:
            raise KeyError(f"No existe un registro con el identificador '{clave}'.")
        self.__datos[clave] = entidad

    def eliminar(self, identificador: str) -> None:
        clave = self._validar_identificador(identificador)
        if clave not in self.__datos:
            raise KeyError(f"No existe un registro con el identificador '{clave}'.")
        del self.__datos[clave]
