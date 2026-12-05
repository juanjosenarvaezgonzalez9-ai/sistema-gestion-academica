from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction

from api.models import (
    Aprendiz,
    Calificacion,
    Curso,
    Inscripcion,
    Modalidad,
    Persona,
    Profesor,
)


class Command(BaseCommand):
    help = "Carga modalidades base y datos de prueba equivalentes al aplicativo de consola."

    @transaction.atomic
    def handle(self, *args, **options):
        titulada, _ = Modalidad.objects.get_or_create(
            codigo="TITULADA",
            defaults={
                "nombre": "Formación Titulada",
                "descripcion": "Programa de formación técnica o tecnológica conducente a título.",
                "activa": True,
            },
        )
        complementaria, _ = Modalidad.objects.get_or_create(
            codigo="COMPLEMENTARIA",
            defaults={
                "nombre": "Formación Complementaria",
                "descripcion": "Curso corto de actualización o profundización de competencias.",
                "activa": True,
            },
        )

        p_prof1, _ = Persona.objects.get_or_create(
            documento="1001", defaults={"nombre": "Carlos Andrés Gómez", "edad": 38}
        )
        prof1, _ = Profesor.objects.get_or_create(
            persona=p_prof1,
            defaults={
                "codigo": "PROF-01",
                "profesion": "Ingeniero de Sistemas",
                "especialidad": "Desarrollo Backend",
            },
        )

        p_prof2, _ = Persona.objects.get_or_create(
            documento="1002", defaults={"nombre": "María Fernanda Rojas", "edad": 34}
        )
        prof2, _ = Profesor.objects.get_or_create(
            persona=p_prof2,
            defaults={
                "codigo": "PROF-02",
                "profesion": "Ingeniera de Datos",
                "especialidad": "Bases de Datos",
            },
        )

        p_apr1, _ = Persona.objects.get_or_create(
            documento="2001", defaults={"nombre": "Luis Felipe Pérez", "edad": 20}
        )
        apr1, _ = Aprendiz.objects.get_or_create(
            persona=p_apr1,
            defaults={
                "correo_electronico": "luis.perez@correo.com",
                "telefono": "3001112233",
            },
        )

        p_apr2, _ = Persona.objects.get_or_create(
            documento="2002", defaults={"nombre": "Ana Sofía Martínez", "edad": 22}
        )
        apr2, _ = Aprendiz.objects.get_or_create(
            persona=p_apr2,
            defaults={
                "correo_electronico": "ana.martinez@correo.com",
                "telefono": "3004445566",
            },
        )

        p_apr3, _ = Persona.objects.get_or_create(
            documento="2003", defaults={"nombre": "Diego Alejandro Ruiz", "edad": 19}
        )
        apr3, _ = Aprendiz.objects.get_or_create(
            persona=p_apr3,
            defaults={
                "correo_electronico": "diego.ruiz@correo.com",
                "telefono": "3007778899",
            },
        )

        cur1, _ = Curso.objects.get_or_create(
            codigo="CUR-01",
            defaults={
                "nombre": "Programación Orientada a Objetos en Python",
                "descripcion": "Fundamentos de POO, principios SOLID y APIs REST.",
                "duracion_horas": 120,
                "modalidad": titulada,
                "profesor": prof1,
            },
        )
        cur2, _ = Curso.objects.get_or_create(
            codigo="CUR-02",
            defaults={
                "nombre": "Diseño de Bases de Datos PostgreSQL",
                "descripcion": "Modelado entidad-relación, normalización y consultas SQL.",
                "duracion_horas": 80,
                "modalidad": complementaria,
                "profesor": prof2,
            },
        )
        cur3, _ = Curso.objects.get_or_create(
            codigo="CUR-03",
            defaults={
                "nombre": "Arquitectura de Servicios Web",
                "descripcion": "Diseño de APIs RESTful y pruebas automatizadas.",
                "duracion_horas": 60,
                "modalidad": complementaria,
                "profesor": prof1,
            },
        )

        inscripciones_notas = [
            (apr1, cur1, [("Taller 1", "4.00"), ("Parcial 1", "3.50"), ("Proyecto", "4.50")]),
            (apr2, cur1, [("Taller 1", "2.50"), ("Parcial 1", "2.80"), ("Proyecto", "2.90")]),
            (apr3, cur1, [("Taller 1", "4.20"), ("Parcial 1", "3.80")]),
            (apr1, cur2, [("Modelo ER", "4.50"), ("SQL", "4.00"), ("Normalización", "4.10")]),
            (apr2, cur3, [("Taller API", "3.00"), ("Parcial", "3.00"), ("Sustentación", "3.00")]),
        ]

        for aprendiz, curso, notas in inscripciones_notas:
            ins, created = Inscripcion.objects.get_or_create(
                aprendiz=aprendiz, curso=curso
            )
            if created:
                for desc, val in notas:
                    Calificacion.objects.create(
                        inscripcion=ins, descripcion=desc, valor=Decimal(val)
                    )

        self.stdout.write(
            self.style.SUCCESS("Datos de prueba cargados correctamente en PostgreSQL.")
        )
