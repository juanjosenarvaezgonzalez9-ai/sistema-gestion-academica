from abc import ABC, abstractmethod
from typing import Generic, Optional, TypeVar

T = TypeVar("T")


class IRepositorioLectura(ABC, Generic[T]):
    @abstractmethod
    def obtener_por_id(self, identificador: str) -> Optional[T]:
        pass

    @abstractmethod
    def listar_todos(self) -> list[T]:
        pass

    @abstractmethod
    def existe(self, identificador: str) -> bool:
        pass


class IRepositorioEscritura(ABC, Generic[T]):
    @abstractmethod
    def guardar(self, identificador: str, entidad: T) -> None:
        pass

    @abstractmethod
    def actualizar(self, identificador: str, entidad: T) -> None:
        pass

    @abstractmethod
    def eliminar(self, identificador: str) -> None:
        pass


class IRepositorio(IRepositorioLectura[T], IRepositorioEscritura[T], ABC):
    pass
