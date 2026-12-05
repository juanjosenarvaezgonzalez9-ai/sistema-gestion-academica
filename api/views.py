from django.db import connection
from django.db.models.deletion import RestrictedError
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response

from .models import (
    Aprendiz,
    Calificacion,
    Curso,
    Inscripcion,
    Modalidad,
    Persona,
    Profesor,
)
from .serializers import (
    AprendizSerializer,
    AsignarProfesorSerializer,
    CalificacionSerializer,
    CambiarEstadoInscripcionSerializer,
    CursoSerializer,
    InscripcionSerializer,
    ModalidadSerializer,
    PersonaSerializer,
    ProfesorSerializer,
)
from .services import (
    evaluar_inscripcion,
    generar_informe_aprendiz,
    generar_informe_curso,
    generar_informe_profesor,
)


class SafeDestroyMixin:
    def destroy(self, request, *args, **kwargs):
        try:
            return super().destroy(request, *args, **kwargs)
        except RestrictedError:
            return Response(
                {"detail": "No se puede eliminar porque tiene registros asociados."},
                status=status.HTTP_409_CONFLICT,
            )


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
def health_check(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1;")
        cursor.fetchone()
    return Response({"status": "ok", "mensaje": "API funcionando correctamente"})


class PersonaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Persona.objects.select_related("profesor", "aprendiz").all()
    serializer_class = PersonaSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["documento", "nombre"]
    ordering_fields = ["id_persona", "nombre", "documento"]


class ProfesorViewSet(SafeDestroyMixin, viewsets.ModelViewSet):
    queryset = Profesor.objects.select_related("persona").all()
    serializer_class = ProfesorSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["codigo", "persona__documento", "persona__nombre", "especialidad"]
    ordering_fields = ["id_profesor", "codigo", "persona__nombre"]

    @action(detail=True, methods=["get"])
    def cursos(self, request, pk=None):
        profesor = self.get_object()
        cursos = profesor.cursos.select_related("modalidad", "profesor__persona").all()
        serializer = CursoSerializer(cursos, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def informe(self, request, pk=None):
        profesor = self.get_object()
        return Response(generar_informe_profesor(profesor))


class AprendizViewSet(SafeDestroyMixin, viewsets.ModelViewSet):
    queryset = Aprendiz.objects.select_related("persona").all()
    serializer_class = AprendizSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["persona__documento", "persona__nombre", "correo_electronico"]
    ordering_fields = ["id_aprendiz", "persona__nombre"]

    @action(detail=True, methods=["get"])
    def cursos(self, request, pk=None):
        aprendiz = self.get_object()
        cursos = Curso.objects.filter(inscripciones__aprendiz=aprendiz).select_related(
            "modalidad", "profesor__persona"
        )
        serializer = CursoSerializer(cursos, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def informe(self, request, pk=None):
        aprendiz = self.get_object()
        return Response(generar_informe_aprendiz(aprendiz))


class ModalidadViewSet(SafeDestroyMixin, viewsets.ModelViewSet):
    queryset = Modalidad.objects.all()
    serializer_class = ModalidadSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["codigo", "nombre"]
    ordering_fields = ["id_modalidad", "nombre"]


class CursoViewSet(SafeDestroyMixin, viewsets.ModelViewSet):
    queryset = Curso.objects.select_related("modalidad", "profesor__persona").all()
    serializer_class = CursoSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["codigo", "nombre", "descripcion", "modalidad__nombre"]
    ordering_fields = ["id_curso", "codigo", "nombre", "duracion_horas"]

    @action(
        detail=True,
        methods=["post", "patch"],
        url_path="asignar-profesor",
        serializer_class=AsignarProfesorSerializer,
    )
    def asignar_profesor(self, request, pk=None):
        curso = self.get_object()
        serializer = AsignarProfesorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        curso.profesor = serializer.validated_data["id_profesor"]
        curso.save(update_fields=["profesor", "actualizado_en"])
        return Response(CursoSerializer(curso).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["get"])
    def aprendices(self, request, pk=None):
        curso = self.get_object()
        aprendices = Aprendiz.objects.filter(inscripciones__curso=curso).select_related(
            "persona"
        )
        serializer = AprendizSerializer(aprendices, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def informe(self, request, pk=None):
        curso = self.get_object()
        return Response(generar_informe_curso(curso))


class InscripcionViewSet(SafeDestroyMixin, viewsets.ModelViewSet):
    queryset = (
        Inscripcion.objects.select_related(
            "aprendiz__persona", "curso__modalidad", "curso__profesor__persona"
        )
        .prefetch_related("calificaciones")
        .all()
    )
    serializer_class = InscripcionSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["aprendiz__persona__documento", "aprendiz__persona__nombre", "curso__codigo"]
    ordering_fields = ["id_inscripcion", "fecha_inscripcion", "estado"]

    def get_queryset(self):
        qs = super().get_queryset()
        aprendiz_id = self.request.query_params.get("aprendiz")
        curso_id = self.request.query_params.get("curso")
        estado = self.request.query_params.get("estado")
        if aprendiz_id:
            qs = qs.filter(aprendiz_id=aprendiz_id)
        if curso_id:
            qs = qs.filter(curso_id=curso_id)
        if estado:
            qs = qs.filter(estado=estado)
        return qs

    @action(
        detail=True,
        methods=["patch"],
        url_path="estado",
        serializer_class=CambiarEstadoInscripcionSerializer,
    )
    def cambiar_estado(self, request, pk=None):
        inscripcion = self.get_object()
        serializer = CambiarEstadoInscripcionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        inscripcion.estado = serializer.validated_data["estado"]
        inscripcion.save(update_fields=["estado", "actualizado_en"])
        return Response(InscripcionSerializer(inscripcion).data)

    @action(detail=True, methods=["get"])
    def rendimiento(self, request, pk=None):
        inscripcion = self.get_object()
        return Response(evaluar_inscripcion(inscripcion))

    @action(detail=True, methods=["get"])
    def calificaciones(self, request, pk=None):
        inscripcion = self.get_object()
        serializer = CalificacionSerializer(inscripcion.calificaciones.all(), many=True)
        return Response(serializer.data)


class CalificacionViewSet(viewsets.ModelViewSet):
    queryset = Calificacion.objects.select_related(
        "inscripcion__aprendiz__persona", "inscripcion__curso"
    ).all()
    serializer_class = CalificacionSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["descripcion", "inscripcion__curso__codigo"]
    ordering_fields = ["id_calificacion", "valor", "fecha_registro"]

    def get_queryset(self):
        qs = super().get_queryset()
        inscripcion_id = self.request.query_params.get("inscripcion")
        if inscripcion_id:
            qs = qs.filter(inscripcion_id=inscripcion_id)
        return qs
