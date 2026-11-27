from typing import Optional

from interfaces.evaluacion import IEvaluador, ResultadoEvaluacion
from interfaces.reportes import IGeneradorInforme
from interfaces.repositorios import IRepositorio
from modelos.aprendiz import Aprendiz
from modelos.calificacion import Calificacion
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
        evaluador: IEvaluador,
        generador_informes: IGeneradorInforme,
    ) -> None:
        self.__repo_profesores: IRepositorio[Profesor] = repo_profesores
        self.__repo_aprendices: IRepositorio[Aprendiz] = repo_aprendices
        self.__repo_cursos: IRepositorio[Curso] = repo_cursos
        self.__repo_inscripciones: IRepositorio[Inscripcion] = repo_inscripciones
        self.__evaluador: IEvaluador = evaluador
        self.__generador_informes: IGeneradorInforme = generador_informes

    def registrar_profesor(self, profesor: Profesor) -> Profesor:
        """Registra un profesor validando que no existan documento ni código duplicados."""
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
        """Retorna la lista de todos los profesores registrados."""
        return self.__repo_profesores.listar_todos()

    def buscar_profesor_por_documento(self, documento: str) -> Optional[Profesor]:
        """Busca un profesor por su número de documento."""
        if not isinstance(documento, str) or not documento.strip():
            raise ValueError("El documento de búsqueda debe ser una cadena no vacía.")
        return self.__repo_profesores.obtener_por_id(documento.strip())

    def registrar_aprendiz(self, aprendiz: Aprendiz) -> Aprendiz:
        """Registra un aprendiz validando que no exista un documento duplicado."""
        if not isinstance(aprendiz, Aprendiz):
            raise TypeError("Se esperaba una instancia de Aprendiz.")

        if self.__repo_aprendices.existe(aprendiz.documento):
            raise ValueError(
                f"Ya existe un aprendiz registrado con el documento '{aprendiz.documento}'."
            )

        self.__repo_aprendices.guardar(aprendiz.documento, aprendiz)
        return aprendiz

    def listar_aprendices(self) -> list[Aprendiz]:
        """Retorna la lista de todos los aprendices registrados."""
        return self.__repo_aprendices.listar_todos()

    def buscar_aprendiz_por_documento(self, documento: str) -> Optional[Aprendiz]:
        """Busca un aprendiz por su número de documento."""
        if not isinstance(documento, str) or not documento.strip():
            raise ValueError("El documento de búsqueda debe ser una cadena no vacía.")
        return self.__repo_aprendices.obtener_por_id(documento.strip())

    def listar_personas_sistema(self) -> list[Persona]:
        """Retorna todas las personas (profesores y aprendices) aplicando Polimorfismo y LSP."""
        personas: list[Persona] = []
        personas.extend(self.__repo_profesores.listar_todos())
        personas.extend(self.__repo_aprendices.listar_todos())
        return personas

    def registrar_curso(self, curso: Curso) -> Curso:
        """Registra un curso validando que no exista un código duplicado."""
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
        """Retorna la lista de todos los cursos registrados."""
        return self.__repo_cursos.listar_todos()

    def buscar_curso_por_codigo(self, codigo: str) -> Optional[Curso]:
        """Busca un curso por su código único."""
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
        """Asigna un profesor registrado a un curso existente."""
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
        """Retorna los cursos asignados a un profesor dado su número de documento."""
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
        """Inscribe un aprendiz en un curso validando existencia y evitando duplicados."""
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
        """Obtiene una inscripción específica a partir del documento del aprendiz y código del curso."""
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
        """Retorna la lista de cursos en los que está inscrito un aprendiz."""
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
        """Retorna la lista de aprendices inscritos en un curso dado."""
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

    def _obtener_inscripciones_de_curso(self, codigo_curso: str) -> list[Inscripcion]:
        curso = self.buscar_curso_por_codigo(codigo_curso)
        if curso is None:
            raise ValueError(
                f"No existe un curso registrado con el código '{codigo_curso.strip()}'."
            )
        return [
            inscripcion
            for inscripcion in self.__repo_inscripciones.listar_todos()
            if inscripcion.curso.codigo == curso.codigo
        ]

    def _obtener_inscripciones_de_aprendiz(
        self,
        documento_aprendiz: str,
    ) -> list[Inscripcion]:
        aprendiz = self.buscar_aprendiz_por_documento(documento_aprendiz)
        if aprendiz is None:
            raise ValueError(
                f"No existe un aprendiz registrado con el documento '{documento_aprendiz.strip()}'."
            )
        return [
            inscripcion
            for inscripcion in self.__repo_inscripciones.listar_todos()
            if inscripcion.aprendiz.documento == aprendiz.documento
        ]

    def registrar_calificacion(
        self,
        documento_aprendiz: str,
        codigo_curso: str,
        descripcion: str,
        valor: float,
    ) -> Calificacion:
        """Registra una calificación en una inscripción existente (permite 3 o más notas)."""
        inscripcion = self.obtener_inscripcion(documento_aprendiz, codigo_curso)
        if inscripcion is None:
            raise ValueError(
                f"El aprendiz '{documento_aprendiz.strip()}' no está inscrito en el curso '{codigo_curso.strip()}'."
            )

        calificacion = Calificacion(
            codigo_curso=inscripcion.curso.codigo,
            documento_aprendiz=inscripcion.aprendiz.documento,
            descripcion=descripcion,
            valor=valor,
        )
        inscripcion.agregar_calificacion(calificacion)
        self.__repo_inscripciones.actualizar(inscripcion.clave, inscripcion)
        return calificacion

    def modificar_calificacion(
        self,
        documento_aprendiz: str,
        codigo_curso: str,
        indice: int,
        nuevo_valor: float,
        nueva_descripcion: Optional[str] = None,
    ) -> Calificacion:
        """Modifica una calificación existente por su índice dentro de la inscripción."""
        inscripcion = self.obtener_inscripcion(documento_aprendiz, codigo_curso)
        if inscripcion is None:
            raise ValueError(
                f"El aprendiz '{documento_aprendiz.strip()}' no está inscrito en el curso '{codigo_curso.strip()}'."
            )

        calificacion = inscripcion.modificar_calificacion(
            indice=indice,
            nuevo_valor=nuevo_valor,
            nueva_descripcion=nueva_descripcion,
        )
        self.__repo_inscripciones.actualizar(inscripcion.clave, inscripcion)
        return calificacion

    def consultar_rendimiento_aprendiz_en_curso(
        self,
        documento_aprendiz: str,
        codigo_curso: str,
    ) -> ResultadoEvaluacion:
        """Consulta el promedio y estado académico de un aprendiz en un curso específico."""
        inscripcion = self.obtener_inscripcion(documento_aprendiz, codigo_curso)
        if inscripcion is None:
            raise ValueError(
                f"El aprendiz '{documento_aprendiz.strip()}' no está inscrito en el curso '{codigo_curso.strip()}'."
            )
        return self.__evaluador.evaluar(inscripcion.calificaciones)

    def consultar_rendimiento_por_curso(
        self,
        codigo_curso: str,
    ) -> list[tuple[Inscripcion, ResultadoEvaluacion]]:
        """Consulta el rendimiento de todos los aprendices inscritos en un curso."""
        inscripciones = self._obtener_inscripciones_de_curso(codigo_curso)
        return [
            (inscripcion, self.__evaluador.evaluar(inscripcion.calificaciones))
            for inscripcion in inscripciones
        ]

    def consultar_rendimiento_por_aprendiz(
        self,
        documento_aprendiz: str,
    ) -> list[tuple[Inscripcion, ResultadoEvaluacion]]:
        """Consulta el rendimiento de un aprendiz en todos sus cursos inscritos."""
        inscripciones = self._obtener_inscripciones_de_aprendiz(documento_aprendiz)
        return [
            (inscripcion, self.__evaluador.evaluar(inscripcion.calificaciones))
            for inscripcion in inscripciones
        ]

    def generar_informe_curso(self, codigo_curso: str) -> str:
        """Genera el informe académico consolidado de un curso."""
        curso = self.buscar_curso_por_codigo(codigo_curso)
        if curso is None:
            raise ValueError(
                f"No existe un curso registrado con el código '{codigo_curso.strip()}'."
            )
        inscripciones = self._obtener_inscripciones_de_curso(curso.codigo)
        return self.__generador_informes.generar_informe_curso(
            curso=curso,
            inscripciones=inscripciones,
            evaluador=self.__evaluador,
        )

    def generar_informe_aprendiz(self, documento_aprendiz: str) -> str:
        """Genera el informe académico consolidado de un aprendiz."""
        aprendiz = self.buscar_aprendiz_por_documento(documento_aprendiz)
        if aprendiz is None:
            raise ValueError(
                f"No existe un aprendiz registrado con el documento '{documento_aprendiz.strip()}'."
            )
        inscripciones = self._obtener_inscripciones_de_aprendiz(aprendiz.documento)
        return self.__generador_informes.generar_informe_aprendiz(
            aprendiz=aprendiz,
            inscripciones=inscripciones,
            evaluador=self.__evaluador,
        )

    def generar_informe_profesor(self, documento_profesor: str) -> str:
        """Genera el informe académico consolidado de un profesor y sus cursos asignados."""
        profesor = self.buscar_profesor_por_documento(documento_profesor)
        if profesor is None:
            raise ValueError(
                f"No existe un profesor registrado con el documento '{documento_profesor.strip()}'."
            )
        cursos = self.obtener_cursos_de_profesor(profesor.documento)
        inscripciones_por_curso = {
            curso.codigo: self._obtener_inscripciones_de_curso(curso.codigo)
            for curso in cursos
        }
        return self.__generador_informes.generar_informe_profesor(
            profesor=profesor,
            cursos=cursos,
            inscripciones_por_curso=inscripciones_por_curso,
            evaluador=self.__evaluador,
        )

    def validar_profesor_en_curso(
        self,
        documento_profesor: str,
        codigo_curso: str,
    ) -> Curso:
        """Valida que el curso exista y esté asignado al profesor autenticado."""
        profesor = self.buscar_profesor_por_documento(documento_profesor)
        if profesor is None:
            raise ValueError(
                f"No existe un profesor registrado con el documento '{documento_profesor.strip()}'."
            )

        curso = self.buscar_curso_por_codigo(codigo_curso)
        if curso is None:
            raise ValueError(
                f"No existe un curso registrado con el código '{codigo_curso.strip()}'."
            )

        if curso.profesor is None or curso.profesor.documento != profesor.documento:
            raise PermissionError(
                f"Acceso denegado: el curso '{curso.codigo}' no está asignado al profesor '{profesor.nombre}'."
            )
        return curso

    def obtener_aprendices_de_curso_profesor(
        self,
        documento_profesor: str,
        codigo_curso: str,
    ) -> list[Aprendiz]:
        """Retorna los aprendices inscritos validando que el curso pertenezca al profesor."""
        curso = self.validar_profesor_en_curso(documento_profesor, codigo_curso)
        return self.obtener_aprendices_de_curso(curso.codigo)

    def registrar_calificacion_profesor(
        self,
        documento_profesor: str,
        documento_aprendiz: str,
        codigo_curso: str,
        descripcion: str,
        valor: float,
    ) -> Calificacion:
        """Registra una calificación validando que el curso pertenezca al profesor."""
        curso = self.validar_profesor_en_curso(documento_profesor, codigo_curso)
        return self.registrar_calificacion(
            documento_aprendiz=documento_aprendiz,
            codigo_curso=curso.codigo,
            descripcion=descripcion,
            valor=valor,
        )

    def modificar_calificacion_profesor(
        self,
        documento_profesor: str,
        documento_aprendiz: str,
        codigo_curso: str,
        indice: int,
        nuevo_valor: float,
        nueva_descripcion: Optional[str] = None,
    ) -> Calificacion:
        """Modifica una calificación validando que el curso pertenezca al profesor."""
        curso = self.validar_profesor_en_curso(documento_profesor, codigo_curso)
        return self.modificar_calificacion(
            documento_aprendiz=documento_aprendiz,
            codigo_curso=curso.codigo,
            indice=indice,
            nuevo_valor=nuevo_valor,
            nueva_descripcion=nueva_descripcion,
        )

    def consultar_rendimiento_curso_profesor(
        self,
        documento_profesor: str,
        codigo_curso: str,
    ) -> list[tuple[Inscripcion, ResultadoEvaluacion]]:
        """Consulta promedios y estados del curso validando que pertenezca al profesor."""
        curso = self.validar_profesor_en_curso(documento_profesor, codigo_curso)
        return self.consultar_rendimiento_por_curso(curso.codigo)
