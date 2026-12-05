from rest_framework import status
from rest_framework.test import APITestCase

from .models import Modalidad


class GestionAcademicaAPITests(APITestCase):
    def setUp(self):
        self.modalidad = Modalidad.objects.create(
            codigo="TITULADA",
            nombre="Formación Titulada",
            descripcion="Programa conducente a título.",
            activa=True,
        )

    def test_health_check_y_swagger(self):
        res_health = self.client.get("/api/health/")
        self.assertEqual(res_health.status_code, status.HTTP_200_OK)
        self.assertEqual(res_health.data["status"], "ok")

        res_schema = self.client.get("/api/schema/")
        self.assertEqual(res_schema.status_code, status.HTTP_200_OK)

        res_docs = self.client.get("/api/docs/")
        self.assertEqual(res_docs.status_code, status.HTTP_200_OK)

    def test_flujo_completo_academico(self):
        res_prof = self.client.post(
            "/api/profesores/",
            {
                "documento": "1001",
                "nombre": "Carlos Gómez",
                "edad": 38,
                "codigo": "prof-01",
                "profesion": "Ingeniero de Sistemas",
                "especialidad": "Backend",
            },
            format="json",
        )
        self.assertEqual(res_prof.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res_prof.data["codigo"], "PROF-01")
        id_profesor = res_prof.data["id_profesor"]

        res_prof_dup = self.client.post(
            "/api/profesores/",
            {
                "documento": "1009",
                "nombre": "Otro Profesor",
                "edad": 40,
                "codigo": "PROF-01",
                "profesion": "Docente",
                "especialidad": "Redes",
            },
            format="json",
        )
        self.assertEqual(res_prof_dup.status_code, status.HTTP_400_BAD_REQUEST)

        res_apr = self.client.post(
            "/api/aprendices/",
            {
                "documento": "2001",
                "nombre": "Luis Pérez",
                "edad": 20,
                "correo_electronico": "LUIS@CORREO.COM",
                "telefono": "3001112233",
            },
            format="json",
        )
        self.assertEqual(res_apr.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res_apr.data["correo_electronico"], "luis@correo.com")
        id_aprendiz = res_apr.data["id_aprendiz"]

        res_curso = self.client.post(
            "/api/cursos/",
            {
                "codigo": "cur-01",
                "nombre": "Python y PostgreSQL",
                "descripcion": "Desarrollo de APIs REST",
                "duracion_horas": 120,
                "modalidad": self.modalidad.id_modalidad,
            },
            format="json",
        )
        self.assertEqual(res_curso.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res_curso.data["codigo"], "CUR-01")
        id_curso = res_curso.data["id_curso"]

        res_asignar = self.client.post(
            f"/api/cursos/{id_curso}/asignar-profesor/",
            {"id_profesor": id_profesor},
            format="json",
        )
        self.assertEqual(res_asignar.status_code, status.HTTP_200_OK)
        self.assertEqual(res_asignar.data["profesor"], id_profesor)

        res_ins = self.client.post(
            "/api/inscripciones/",
            {"aprendiz": id_aprendiz, "curso": id_curso},
            format="json",
        )
        self.assertEqual(res_ins.status_code, status.HTTP_201_CREATED)
        id_inscripcion = res_ins.data["id_inscripcion"]
        self.assertEqual(res_ins.data["rendimiento"]["estado_academico"], "Pendiente")

        res_ins_dup = self.client.post(
            "/api/inscripciones/",
            {"aprendiz": id_aprendiz, "curso": id_curso},
            format="json",
        )
        self.assertEqual(res_ins_dup.status_code, status.HTTP_400_BAD_REQUEST)

        res_estado = self.client.patch(
            f"/api/inscripciones/{id_inscripcion}/estado/",
            {"estado": "Finalizada"},
            format="json",
        )
        self.assertEqual(res_estado.status_code, status.HTTP_200_OK)
        self.assertEqual(res_estado.data["estado"], "Finalizada")

        res_nota_mala = self.client.post(
            "/api/calificaciones/",
            {"inscripcion": id_inscripcion, "descripcion": "Error", "valor": "5.50"},
            format="json",
        )
        self.assertEqual(res_nota_mala.status_code, status.HTTP_400_BAD_REQUEST)

        for desc, valor in [("Taller 1", "4.00"), ("Parcial 1", "3.00"), ("Proyecto", "3.50")]:
            res_nota = self.client.post(
                "/api/calificaciones/",
                {"inscripcion": id_inscripcion, "descripcion": desc, "valor": valor},
                format="json",
            )
            self.assertEqual(res_nota.status_code, status.HTTP_201_CREATED)

        res_rend = self.client.get(f"/api/inscripciones/{id_inscripcion}/rendimiento/")
        self.assertEqual(res_rend.status_code, status.HTTP_200_OK)
        self.assertEqual(res_rend.data["estado_academico"], "Aprobado")
        self.assertEqual(res_rend.data["promedio"], 3.5)

        res_inf_curso = self.client.get(f"/api/cursos/{id_curso}/informe/")
        self.assertEqual(res_inf_curso.status_code, status.HTTP_200_OK)
        self.assertEqual(res_inf_curso.data["resumen"]["aprobados"], 1)

        res_inf_apr = self.client.get(f"/api/aprendices/{id_aprendiz}/informe/")
        self.assertEqual(res_inf_apr.status_code, status.HTTP_200_OK)
        self.assertEqual(res_inf_apr.data["resumen"]["total_cursos"], 1)

        res_inf_prof = self.client.get(f"/api/profesores/{id_profesor}/informe/")
        self.assertEqual(res_inf_prof.status_code, status.HTTP_200_OK)
        self.assertEqual(res_inf_prof.data["total_cursos_asignados"], 1)

        res_del_mod = self.client.delete(f"/api/modalidades/{self.modalidad.id_modalidad}/")
        self.assertEqual(res_del_mod.status_code, status.HTTP_409_CONFLICT)
