from decimal import Decimal
from django.db import transaction
from rest_framework import serializers
from .models import (
    Aprendiz,
    Calificacion,
    Curso,
    Inscripcion,
    Modalidad,
    Persona,
    Profesor,
)
from .services import evaluar_inscripcion


class PersonaSerializer(serializers.ModelSerializer):
    roles = serializers.SerializerMethodField()

    class Meta:
        model = Persona
        fields = [
            "id_persona",
            "documento",
            "nombre",
            "edad",
            "roles",
            "creado_en",
            "actualizado_en",
        ]
        read_only_fields = ["id_persona", "roles", "creado_en", "actualizado_en"]

    def get_roles(self, obj) -> list[str]:
        roles = []
        if hasattr(obj, "profesor"):
            roles.append("Profesor")
        if hasattr(obj, "aprendiz"):
            roles.append("Aprendiz")
        return roles


class ProfesorSerializer(serializers.ModelSerializer):
    id_persona = serializers.IntegerField(source="persona.id_persona", read_only=True)
    documento = serializers.CharField(source="persona.documento", max_length=30)
    nombre = serializers.CharField(source="persona.nombre", max_length=150)
    edad = serializers.IntegerField(source="persona.edad", min_value=1, max_value=120)

    class Meta:
        model = Profesor
        fields = [
            "id_profesor",
            "id_persona",
            "documento",
            "nombre",
            "edad",
            "codigo",
            "profesion",
            "especialidad",
            "creado_en",
            "actualizado_en",
        ]
        read_only_fields = ["id_profesor", "id_persona", "creado_en", "actualizado_en"]

    def validate_codigo(self, value):
        codigo_norm = value.strip().upper()
        if not codigo_norm:
            raise serializers.ValidationError("El código del profesor no puede estar vacío.")
        qs = Profesor.objects.filter(codigo__iexact=codigo_norm)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Ya existe un profesor con ese código.")
        return codigo_norm

    def validate(self, attrs):
        persona_data = attrs.get("persona", {})
        documento = persona_data.get("documento")
        if documento is not None:
            documento = documento.strip()
            if not documento:
                raise serializers.ValidationError(
                    {"documento": "El documento no puede estar vacío."}
                )
            persona_data["documento"] = documento
            qs = Profesor.objects.filter(persona__documento=documento)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"documento": "Ya existe un profesor registrado con ese documento."}
                )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        persona_data = validated_data.pop("persona")
        documento = persona_data["documento"]
        persona, created = Persona.objects.get_or_create(
            documento=documento,
            defaults={
                "nombre": persona_data["nombre"],
                "edad": persona_data["edad"],
            },
        )
        if not created:
            persona.nombre = persona_data["nombre"]
            persona.edad = persona_data["edad"]
            persona.save()
        return Profesor.objects.create(persona=persona, **validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        persona_data = validated_data.pop("persona", None)
        if persona_data:
            persona = instance.persona
            nuevo_doc = persona_data.get("documento", persona.documento)
            if (
                nuevo_doc != persona.documento
                and Persona.objects.filter(documento=nuevo_doc).exclude(pk=persona.pk).exists()
            ):
                raise serializers.ValidationError(
                    {"documento": "Ya existe otra persona con ese documento."}
                )
            persona.documento = nuevo_doc
            persona.nombre = persona_data.get("nombre", persona.nombre)
            persona.edad = persona_data.get("edad", persona.edad)
            persona.save()

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class AprendizSerializer(serializers.ModelSerializer):
    id_persona = serializers.IntegerField(source="persona.id_persona", read_only=True)
    documento = serializers.CharField(source="persona.documento", max_length=30)
    nombre = serializers.CharField(source="persona.nombre", max_length=150)
    edad = serializers.IntegerField(source="persona.edad", min_value=1, max_value=120)

    class Meta:
        model = Aprendiz
        fields = [
            "id_aprendiz",
            "id_persona",
            "documento",
            "nombre",
            "edad",
            "correo_electronico",
            "telefono",
            "creado_en",
            "actualizado_en",
        ]
        read_only_fields = ["id_aprendiz", "id_persona", "creado_en", "actualizado_en"]

    def validate_correo_electronico(self, value):
        correo = value.strip().lower()
        qs = Aprendiz.objects.filter(correo_electronico__iexact=correo)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError(
                "Ya existe un aprendiz registrado con ese correo electrónico."
            )
        return correo

    def validate(self, attrs):
        persona_data = attrs.get("persona", {})
        documento = persona_data.get("documento")
        if documento is not None:
            documento = documento.strip()
            if not documento:
                raise serializers.ValidationError(
                    {"documento": "El documento no puede estar vacío."}
                )
            persona_data["documento"] = documento
            qs = Aprendiz.objects.filter(persona__documento=documento)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError(
                    {"documento": "Ya existe un aprendiz registrado con ese documento."}
                )
        return attrs

    @transaction.atomic
    def create(self, validated_data):
        persona_data = validated_data.pop("persona")
        documento = persona_data["documento"]
        persona, created = Persona.objects.get_or_create(
            documento=documento,
            defaults={
                "nombre": persona_data["nombre"],
                "edad": persona_data["edad"],
            },
        )
        if not created:
            persona.nombre = persona_data["nombre"]
            persona.edad = persona_data["edad"]
            persona.save()
        return Aprendiz.objects.create(persona=persona, **validated_data)

    @transaction.atomic
    def update(self, instance, validated_data):
        persona_data = validated_data.pop("persona", None)
        if persona_data:
            persona = instance.persona
            nuevo_doc = persona_data.get("documento", persona.documento)
            if (
                nuevo_doc != persona.documento
                and Persona.objects.filter(documento=nuevo_doc).exclude(pk=persona.pk).exists()
            ):
                raise serializers.ValidationError(
                    {"documento": "Ya existe otra persona con ese documento."}
                )
            persona.documento = nuevo_doc
            persona.nombre = persona_data.get("nombre", persona.nombre)
            persona.edad = persona_data.get("edad", persona.edad)
            persona.save()

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance


class ModalidadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Modalidad
        fields = [
            "id_modalidad",
            "codigo",
            "nombre",
            "descripcion",
            "activa",
            "creado_en",
        ]
        read_only_fields = ["id_modalidad", "creado_en"]

    def validate_codigo(self, value):
        codigo_norm = value.strip().upper()
        qs = Modalidad.objects.filter(codigo__iexact=codigo_norm)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Ya existe una modalidad con ese código.")
        return codigo_norm


class CursoSerializer(serializers.ModelSerializer):
    modalidad_nombre = serializers.CharField(source="modalidad.nombre", read_only=True)
    profesor_nombre = serializers.SerializerMethodField()

    class Meta:
        model = Curso
        fields = [
            "id_curso",
            "codigo",
            "nombre",
            "descripcion",
            "duracion_horas",
            "modalidad",
            "modalidad_nombre",
            "profesor",
            "profesor_nombre",
            "creado_en",
            "actualizado_en",
        ]
        read_only_fields = [
            "id_curso",
            "modalidad_nombre",
            "profesor_nombre",
            "creado_en",
            "actualizado_en",
        ]

    def get_profesor_nombre(self, obj) -> str | None:
        return obj.profesor.persona.nombre if obj.profesor else None

    def validate_codigo(self, value):
        codigo_norm = value.strip().upper()
        qs = Curso.objects.filter(codigo__iexact=codigo_norm)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("Ya existe un curso con ese código.")
        return codigo_norm

    def validate_duracion_horas(self, value):
        if value <= 0:
            raise serializers.ValidationError("La duración en horas debe ser mayor a 0.")
        return value

    def validate_modalidad(self, value):
        if not value.activa and (not self.instance or self.instance.modalidad_id != value.pk):
            raise serializers.ValidationError(
                "No se puede asignar una modalidad inactiva a un curso."
            )
        return value


class AsignarProfesorSerializer(serializers.Serializer):
    id_profesor = serializers.PrimaryKeyRelatedField(
        queryset=Profesor.objects.all(),
        allow_null=True,
        required=True,
    )


class CalificacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calificacion
        fields = [
            "id_calificacion",
            "inscripcion",
            "descripcion",
            "valor",
            "fecha_registro",
            "actualizado_en",
        ]
        read_only_fields = ["id_calificacion", "fecha_registro", "actualizado_en"]

    def validate_valor(self, value):
        if value < Decimal("0.00") or value > Decimal("5.00"):
            raise serializers.ValidationError("La calificación debe estar entre 0.00 y 5.00.")
        return value


class InscripcionSerializer(serializers.ModelSerializer):
    aprendiz_nombre = serializers.CharField(source="aprendiz.persona.nombre", read_only=True)
    aprendiz_documento = serializers.CharField(source="aprendiz.persona.documento", read_only=True)
    curso_codigo = serializers.CharField(source="curso.codigo", read_only=True)
    curso_nombre = serializers.CharField(source="curso.nombre", read_only=True)
    calificaciones = CalificacionSerializer(many=True, read_only=True)
    rendimiento = serializers.SerializerMethodField()

    class Meta:
        model = Inscripcion
        fields = [
            "id_inscripcion",
            "aprendiz",
            "aprendiz_documento",
            "aprendiz_nombre",
            "curso",
            "curso_codigo",
            "curso_nombre",
            "fecha_inscripcion",
            "estado",
            "calificaciones",
            "rendimiento",
            "creado_en",
            "actualizado_en",
        ]
        read_only_fields = [
            "id_inscripcion",
            "aprendiz_documento",
            "aprendiz_nombre",
            "curso_codigo",
            "curso_nombre",
            "calificaciones",
            "rendimiento",
            "creado_en",
            "actualizado_en",
        ]

    def get_rendimiento(self, obj) -> dict:
        return evaluar_inscripcion(obj)


class CambiarEstadoInscripcionSerializer(serializers.Serializer):
    estado = serializers.ChoiceField(choices=Inscripcion.Estado.choices)
