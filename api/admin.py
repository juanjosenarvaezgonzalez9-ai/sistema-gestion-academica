from django.contrib import admin
from .models import (
    Aprendiz,
    Calificacion,
    Curso,
    Inscripcion,
    Modalidad,
    Persona,
    Profesor,
)


@admin.register(Persona)
class PersonaAdmin(admin.ModelAdmin):
    list_display = ("id_persona", "documento", "nombre", "edad", "creado_en")
    search_fields = ("documento", "nombre")


@admin.register(Profesor)
class ProfesorAdmin(admin.ModelAdmin):
    list_display = ("id_profesor", "codigo", "persona", "profesion", "especialidad")
    search_fields = ("codigo", "persona__nombre", "persona__documento", "especialidad")


@admin.register(Aprendiz)
class AprendizAdmin(admin.ModelAdmin):
    list_display = ("id_aprendiz", "persona", "correo_electronico", "telefono")
    search_fields = ("persona__nombre", "persona__documento", "correo_electronico")


@admin.register(Modalidad)
class ModalidadAdmin(admin.ModelAdmin):
    list_display = ("id_modalidad", "codigo", "nombre", "activa", "creado_en")
    list_filter = ("activa",)
    search_fields = ("codigo", "nombre")


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ("id_curso", "codigo", "nombre", "duracion_horas", "modalidad", "profesor")
    list_filter = ("modalidad",)
    search_fields = ("codigo", "nombre", "descripcion")


@admin.register(Inscripcion)
class InscripcionAdmin(admin.ModelAdmin):
    list_display = ("id_inscripcion", "aprendiz", "curso", "fecha_inscripcion", "estado")
    list_filter = ("estado", "curso")
    search_fields = ("aprendiz__persona__nombre", "aprendiz__persona__documento", "curso__codigo")


@admin.register(Calificacion)
class CalificacionAdmin(admin.ModelAdmin):
    list_display = ("id_calificacion", "inscripcion", "descripcion", "valor", "fecha_registro")
    search_fields = ("descripcion", "inscripcion__curso__codigo", "inscripcion__aprendiz__persona__documento")
