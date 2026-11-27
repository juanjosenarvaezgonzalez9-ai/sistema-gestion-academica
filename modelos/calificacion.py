class Calificacion:
    NOTA_MINIMA: float = 0.0
    NOTA_MAXIMA: float = 5.0

    def __init__(
        self,
        codigo_curso: str,
        documento_aprendiz: str,
        descripcion: str,
        valor: float,
    ) -> None:
        self.__codigo_curso: str = ""
        self.__documento_aprendiz: str = ""
        self.__descripcion: str = ""
        self.__valor: float = 0.0

        self.codigo_curso = codigo_curso
        self.documento_aprendiz = documento_aprendiz
        self.descripcion = descripcion
        self.valor = valor

    @property
    def codigo_curso(self) -> str:
        return self.__codigo_curso

    @codigo_curso.setter
    def codigo_curso(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("El código del curso debe ser una cadena de texto no vacía.")
        self.__codigo_curso = valor.strip()

    @property
    def documento_aprendiz(self) -> str:
        return self.__documento_aprendiz

    @documento_aprendiz.setter
    def documento_aprendiz(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(
                "El documento del aprendiz debe ser una cadena de texto no vacía."
            )
        self.__documento_aprendiz = valor.strip()

    @property
    def descripcion(self) -> str:
        return self.__descripcion

    @descripcion.setter
    def descripcion(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError(
                "La descripción de la calificación debe ser una cadena de texto no vacía."
            )
        self.__descripcion = valor.strip()

    @property
    def valor(self) -> float:
        return self.__valor

    @valor.setter
    def valor(self, nota: float) -> None:
        if isinstance(nota, bool) or not isinstance(nota, (int, float)):
            raise TypeError("La calificación debe ser un valor numérico.")
        nota_float = float(nota)
        if nota_float < self.NOTA_MINIMA or nota_float > self.NOTA_MAXIMA:
            raise ValueError(
                f"La calificación debe estar entre {self.NOTA_MINIMA:.1f} y {self.NOTA_MAXIMA:.1f}."
            )
        self.__valor = nota_float

    def mostrar_informacion(self) -> str:
        return f"{self.descripcion}: {self.valor:.2f}"
