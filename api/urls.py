from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AprendizViewSet,
    CalificacionViewSet,
    CursoViewSet,
    InscripcionViewSet,
    ModalidadViewSet,
    PersonaViewSet,
    ProfesorViewSet,
    health_check,
)

router = DefaultRouter()
router.register(r"personas", PersonaViewSet, basename="persona")
router.register(r"profesores", ProfesorViewSet, basename="profesor")
router.register(r"aprendices", AprendizViewSet, basename="aprendiz")
router.register(r"modalidades", ModalidadViewSet, basename="modalidad")
router.register(r"cursos", CursoViewSet, basename="curso")
router.register(r"inscripciones", InscripcionViewSet, basename="inscripcion")
router.register(r"calificaciones", CalificacionViewSet, basename="calificacion")

urlpatterns = [
    path("health/", health_check, name="health-check"),
    path("", include(router.urls)),
]
