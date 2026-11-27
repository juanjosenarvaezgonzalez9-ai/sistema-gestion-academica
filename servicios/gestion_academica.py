from typing import Optional

from interfaces.repositorios import IRepositorio
from modelos.aprendiz import Aprendiz
from modelos.curso import Curso
from modelos.inscripcion import Inscripcion
from modelos.persona import Persona
from modelos.profesor import Profesor


class GestionAcademica:
    def __init__(
        self,
        repo_profesores: IRepositorio[Profesor],
        repo_aprendices: IRepositorio[Aprendiz],
        repo_cursos: IRepositorio[Curso],
        repo_inscripciones: IRepositorio[Inscripcion],
    ) -> None:
        self.__repo_profesores: IRepositorio[Profesor] = repo_profesores
        self.__repo_aprendices: IRepositorio[Aprendiz] = repo_aprendices
        self.__repo_cursos: IRepositorio[Curso] = repo_cursos
        self.__repo_inscripciones: IRepositorio[Inscripcion] = repo_inscripciones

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

    def registrar_curso(self, curso: Curso) -> Curso:
        if not isinstance(curso, Curso):
            raise TypeError("Se esperaba una instancia de Curso.")

        codigo_normalizado = curso.codigo.casefold()
        for existente in self.__repo_cursos.listar_todos():
            if existente.codigo.casefold() == codigo_normalizado:
                raise ValueError(
                    f"Ya existe un curso registrado con el código '{curso.codigo}'."
                )

        if curso.profesor is not None and not self.__repo_profesores.existe(
            curso.profesor.documento
        ):
            raise ValueError(
                f"El profesor con documento '{curso.profesor.documento}' no está registrado."
            )

        self.__repo_cursos.guardar(curso.codigo, curso)
        return curso

    def listar_cursos(self) -> list[Curso]:
        return self.__repo_cursos.listar_todos()

    def buscar_curso_por_codigo(self, codigo: str) -> Optional[Curso]:
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("El código de búsqueda debe ser una cadena no vacía.")

        codigo_limpio = codigo.strip()
        curso = self.__repo_cursos.obtener_por_id(codigo_limpio)
        if curso is not None:
            return curso

        codigo_normalizado = codigo_limpio.casefold()
        for existente in self.__repo_cursos.listar_todos():
            if existente.codigo.casefold() == codigo_normalizado:
                return existente
        return None

    def asignar_profesor_a_curso(
        self,
        codigo_curso: str,
        documento_profesor: str,
    ) -> Curso:
        curso = self.buscar_curso_por_codigo(codigo_curso)
        if curso is None:
            raise ValueError(
                f"No existe un curso registrado con el código '{codigo_curso.strip()}'."
            )

        profesor = self.buscar_profesor_por_documento(documento_profesor)
        if profesor is None:
            raise ValueError(
                f"No existe un profesor registrado con el documento '{documento_profesor.strip()}'."
            )

        curso.asignar_profesor(profesor)
        self.__repo_cursos.actualizar(curso.codigo, curso)
        return curso

    def obtener_cursos_de_profesor(self, documento_profesor: str) -> list[Curso]:
        profesor = self.buscar_profesor_por_documento(documento_profesor)
        if profesor is None:
            raise ValueError(
                f"No existe un profesor registrado con el documento '{documento_profesor.strip()}'."
            )

        return [
            curso
            for curso in self.__repo_cursos.listar_todos()
            if curso.profesor is not None and curso.profesor.documento == profesor.documento
        ]

    def inscribir_aprendiz(
        self,
        documento_aprendiz: str,
        codigo_curso: str,
        fecha_inscripcion: Optional[str] = None,
        estado: str = "Activa",
    ) -> Inscripcion:
        aprendiz = self.buscar_aprendiz_por_documento(documento_aprendiz)
        if aprendiz is None:
            raise ValueError(
                f"No existe un aprendiz registrado con el documento '{documento_aprendiz.strip()}'."
            )

        curso = self.buscar_curso_por_codigo(codigo_curso)
        if curso is None:
            raise ValueError(
                f"No existe un curso registrado con el código '{codigo_curso.strip()}'."
            )

        clave = Inscripcion.generar_clave(aprendiz.documento, curso.codigo)
        if self.__repo_inscripciones.existe(clave):
            raise ValueError(
                f"El aprendiz '{aprendiz.nombre}' ya se encuentra inscrito en el curso '{curso.nombre}'."
            )

        inscripcion = Inscripcion(
            aprendiz=aprendiz,
            curso=curso,
            fecha_inscripcion=fecha_inscripcion,
            estado=estado,
        )
        self.__repo_inscripciones.guardar(clave, inscripcion)
        return inscripcion

    def obtener_inscripcion(
        self,
        documento_aprendiz: str,
        codigo_curso: str,
    ) -> Optional[Inscripcion]:
        clave_directa = Inscripcion.generar_clave(documento_aprendiz, codigo_curso)
        inscripcion = self.__repo_inscripciones.obtener_por_id(clave_directa)
        if inscripcion is not None:
            return inscripcion

        curso = self.buscar_curso_por_codigo(codigo_curso)
        if curso is not None:
            clave_canonica = Inscripcion.generar_clave(documento_aprendiz, curso.codigo)
            return self.__repo_inscripciones.obtener_por_id(clave_canonica)
        return None

    def obtener_cursos_de_aprendiz(self, documento_aprendiz: str) -> list[Curso]:
        aprendiz = self.buscar_aprendiz_por_documento(documento_aprendiz)
        if aprendiz is None:
            raise ValueError(
                f"No existe un aprendiz registrado con el documento '{documento_aprendiz.strip()}'."
            )

        return [
            inscripcion.curso
            for inscripcion in self.__repo_inscripciones.listar_todos()
            if inscripcion.aprendiz.documento == aprendiz.documento
        ]

    def obtener_aprendices_de_curso(self, codigo_curso: str) -> list[Aprendiz]:
        curso = self.buscar_curso_por_codigo(codigo_curso)
        if curso is None:
            raise ValueError(
                f"No existe un curso registrado con el código '{codigo_curso.strip()}'."
            )

        return [
            inscripcion.aprendiz
            for inscripcion in self.__repo_inscripciones.listar_todos()
            if inscripcion.curso.codigo == curso.codigo
        ]
