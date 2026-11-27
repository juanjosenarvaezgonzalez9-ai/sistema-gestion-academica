import unittest

from main import cargar_datos_prueba, crear_gestion_academica
from modelos.aprendiz import Aprendiz
from modelos.calificacion import Calificacion
from modelos.curso import Curso
from modelos.modalidad import (
    FormacionComplementaria,
    FormacionTitulada,
    ModalidadCurso,
)
from modelos.persona import Persona
from modelos.profesor import Profesor


class ModalidadDualPrueba(ModalidadCurso):
    def obtener_tipo(self) -> str:
        return "Formación Dual"

    def obtener_descripcion(self) -> str:
        return "Formación combinada en centro educativo y empresa."


class TestSistemaGestionAcademica(unittest.TestCase):

    def setUp(self) -> None:
        self.servicio = crear_gestion_academica()
        self.profesor1 = Profesor(
            "Ana Gómez", "1001", 35, "Ingeniera de Sistemas", "PROF-01", "Arquitectura"
        )
        self.profesor2 = Profesor(
            "Carlos Ruiz", "1002", 40, "Ingeniero de Datos", "PROF-02", "Bases de Datos"
        )
        self.aprendiz1 = Aprendiz("Luis Pérez", "2001", 20, "luis@correo.com")
        self.aprendiz2 = Aprendiz("María Torres", "2002", 22, "maria@correo.com")
        self.curso1 = Curso(
            "CUR-01", "ADSO", "Desarrollo de software", 3984, FormacionTitulada()
        )
        self.curso2 = Curso(
            "CUR-02", "Python SOLID", "Diseño limpio", 48, FormacionComplementaria()
        )

        self.servicio.registrar_profesor(self.profesor1)
        self.servicio.registrar_profesor(self.profesor2)
        self.servicio.registrar_aprendiz(self.aprendiz1)
        self.servicio.registrar_aprendiz(self.aprendiz2)
        self.servicio.registrar_curso(self.curso1)
        self.servicio.registrar_curso(self.curso2)
        self.servicio.asignar_profesor_a_curso("CUR-01", "1001")
        self.servicio.asignar_profesor_a_curso("CUR-02", "1002")

    def test_bloqueo_duplicados(self) -> None:
        """Verifica que no se permitan profesores, aprendices, cursos ni inscripciones duplicadas."""
        with self.assertRaises(ValueError):
            self.servicio.registrar_profesor(
                Profesor("Otro", "1001", 30, "Docente", "PROF-99", "Redes")
            )
        with self.assertRaises(ValueError):
            self.servicio.registrar_profesor(
                Profesor("Otro", "1099", 30, "Docente", "prof-01", "Redes")
            )
        with self.assertRaises(ValueError):
            self.servicio.registrar_aprendiz(
                Aprendiz("Otro Aprendiz", "2001", 21, "otro@correo.com")
            )
        with self.assertRaises(ValueError):
            self.servicio.registrar_curso(
                Curso("cur-01", "Duplicado", "Desc", 20, FormacionComplementaria())
            )

        self.servicio.inscribir_aprendiz("2001", "CUR-01")
        with self.assertRaises(ValueError):
            self.servicio.inscribir_aprendiz("2001", "cur-01")

    def test_notas_fuera_de_rango(self) -> None:
        """Verifica que las calificaciones validen estrictamente el rango 0.0 a 5.0."""
        self.servicio.inscribir_aprendiz("2001", "CUR-01")

        for nota_invalida in (-0.01, -3.0, 5.01, 10.0):
            with self.assertRaises(ValueError):
                Calificacion("CUR-01", "2001", "Quiz", nota_invalida)
            with self.assertRaises(ValueError):
                self.servicio.registrar_calificacion("2001", "CUR-01", "Quiz", nota_invalida)

        with self.assertRaises(TypeError):
            Calificacion("CUR-01", "2001", "Quiz", True)  # type: ignore[arg-type]

        # Extremos válidos: 0.0 y 5.0
        c_min = self.servicio.registrar_calificacion("2001", "CUR-01", "Nota mínima", 0.0)
        c_max = self.servicio.registrar_calificacion("2001", "CUR-01", "Nota máxima", 5.0)
        self.assertEqual(c_min.valor, 0.0)
        self.assertEqual(c_max.valor, 5.0)

    def test_promedio_dos_decimales_y_minimo_tres_notas(self) -> None:
        """Verifica promedio redondeado a 2 decimales y regla de mínimo 3 calificaciones."""
        self.servicio.inscribir_aprendiz("2001", "CUR-01")

        self.servicio.registrar_calificacion("2001", "CUR-01", "Nota 1", 4.0)
        self.servicio.registrar_calificacion("2001", "CUR-01", "Nota 2", 3.0)
        parcial = self.servicio.consultar_rendimiento_aprendiz_en_curso("2001", "CUR-01")
        self.assertFalse(parcial.cumple_minimo)
        self.assertEqual(parcial.estado, "Pendiente")
        self.assertEqual(parcial.promedio, 3.5)

        # (4.0 + 3.0 + 3.0) / 3 = 3.3333... -> 3.33
        self.servicio.registrar_calificacion("2001", "CUR-01", "Nota 3", 3.0)
        final = self.servicio.consultar_rendimiento_aprendiz_en_curso("2001", "CUR-01")
        self.assertTrue(final.cumple_minimo)
        self.assertEqual(final.promedio, 3.33)
        self.assertEqual(final.estado, "Aprobado")

        # Permitir más de 3 calificaciones (4ta nota)
        self.servicio.registrar_calificacion("2001", "CUR-01", "Nota 4", 4.5)
        con_cuatro = self.servicio.consultar_rendimiento_aprendiz_en_curso("2001", "CUR-01")
        self.assertEqual(con_cuatro.cantidad_calificaciones, 4)
        self.assertEqual(con_cuatro.promedio, 3.62)

    def test_aprobacion_y_reprobacion_umbral_3_0_y_modificacion(self) -> None:
        """Verifica aprobación con 3.0 exacto, reprobación bajo 3.0 y modificación de notas."""
        self.servicio.inscribir_aprendiz("2001", "CUR-01")
        self.servicio.inscribir_aprendiz("2002", "CUR-01")

        # Promedio exacto 3.0 -> Aprobado
        for idx, nota in enumerate((3.0, 3.0, 3.0), start=1):
            self.servicio.registrar_calificacion("2001", "CUR-01", f"Eval {idx}", nota)
        res_aprobado = self.servicio.consultar_rendimiento_aprendiz_en_curso("2001", "CUR-01")
        self.assertEqual(res_aprobado.promedio, 3.0)
        self.assertEqual(res_aprobado.estado, "Aprobado")

        # Promedio 2.99 -> Reprobado ((2.99 + 2.99 + 2.99) / 3 = 2.99)
        for idx, nota in enumerate((2.99, 2.99, 2.99), start=1):
            self.servicio.registrar_calificacion("2002", "CUR-01", f"Eval {idx}", nota)
        res_reprobado = self.servicio.consultar_rendimiento_aprendiz_en_curso("2002", "CUR-01")
        self.assertEqual(res_reprobado.promedio, 2.99)
        self.assertEqual(res_reprobado.estado, "Reprobado")

        # Modificar una nota para pasar a Aprobado
        self.servicio.modificar_calificacion("2002", "CUR-01", 2, 3.05, "Eval 3 Corregida")
        res_corregido = self.servicio.consultar_rendimiento_aprendiz_en_curso("2002", "CUR-01")
        self.assertEqual(res_corregido.promedio, 3.01)
        self.assertEqual(res_corregido.estado, "Aprobado")

    def test_portal_profesor_autorizacion_e_informes(self) -> None:
        """Verifica que el profesor solo opere sus cursos asignados y genere informes."""
        self.servicio.inscribir_aprendiz("2001", "CUR-01")
        self.servicio.inscribir_aprendiz("2001", "CUR-02")

        # Profesor 1 puede operar en CUR-01
        self.servicio.registrar_calificacion_profesor("1001", "2001", "CUR-01", "N1", 4.0)
        self.servicio.registrar_calificacion_profesor("1001", "2001", "CUR-01", "N2", 4.2)
        self.servicio.registrar_calificacion_profesor("1001", "2001", "CUR-01", "N3", 4.4)
        self.servicio.modificar_calificacion_profesor("1001", "2001", "CUR-01", 0, 4.5)

        aprendices = self.servicio.obtener_aprendices_de_curso_profesor("1001", "CUR-01")
        self.assertEqual(aprendices, [self.aprendiz1])

        # Profesor 1 NO puede acceder a CUR-02 (asignado a profesor 2)
        with self.assertRaises(PermissionError):
            self.servicio.obtener_aprendices_de_curso_profesor("1001", "CUR-02")
        with self.assertRaises(PermissionError):
            self.servicio.registrar_calificacion_profesor("1001", "2001", "CUR-02", "N1", 4.0)
        with self.assertRaises(PermissionError):
            self.servicio.consultar_rendimiento_curso_profesor("1001", "CUR-02")

        # Informes generados
        inf_curso = self.servicio.generar_informe_curso("CUR-01")
        inf_aprendiz = self.servicio.generar_informe_aprendiz("2001")
        inf_profesor = self.servicio.generar_informe_profesor("1001")

        self.assertIn("INFORME ACADÉMICO DE CURSO: ADSO (CUR-01)", inf_curso)
        self.assertIn("Aprobado", inf_curso)
        self.assertIn("INFORME ACADÉMICO DE APRENDIZ: Luis Pérez", inf_aprendiz)
        self.assertIn("INFORME ACADÉMICO DE PROFESOR: Ana Gómez", inf_profesor)

    def test_ocp_polimorfismo_y_datos_prueba(self) -> None:
        """Verifica OCP con nueva modalidad, LSP/Polimorfismo y carga de datos de prueba."""
        curso_dual = Curso("CUR-03", "Dual", "Práctica", 100, ModalidadDualPrueba())
        self.servicio.registrar_curso(curso_dual)
        self.assertIn("Formación Dual", curso_dual.mostrar_informacion())

        personas = self.servicio.listar_personas_sistema()
        self.assertEqual(len(personas), 4)
        self.assertTrue(all(isinstance(p, Persona) for p in personas))

        servicio_nuevo = crear_gestion_academica()
        cargados = cargar_datos_prueba(servicio_nuevo)
        self.assertGreater(cargados, 0)
        self.assertEqual(cargar_datos_prueba(servicio_nuevo), 0)
        self.assertEqual(len(servicio_nuevo.listar_profesores()), 2)
        self.assertEqual(len(servicio_nuevo.listar_aprendices()), 3)
        self.assertEqual(len(servicio_nuevo.listar_cursos()), 3)


if __name__ == "__main__":
    unittest.main()
