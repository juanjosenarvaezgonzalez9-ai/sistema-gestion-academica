from decimal import Decimal
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import CheckConstraint, Q, UniqueConstraint
from django.utils import timezone


class Persona(models.Model):
    id_persona = models.AutoField(primary_key=True)
    documento = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=150)
    edad = models.SmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(120)]
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "persona"
        ordering = ["id_persona"]
        verbose_name = "Persona"
        verbose_name_plural = "Personas"
        constraints = [
            CheckConstraint(
                condition=Q(edad__gte=1) & Q(edad__lte=120),
                name="chk_persona_edad_rango",
            ),
        ]

    def save(self, *args, **kwargs):
        self.documento = self.documento.strip()
        self.nombre = self.nombre.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nombre} ({self.documento})"


class Profesor(models.Model):
    id_profesor = models.AutoField(primary_key=True)
    persona = models.OneToOneField(
        Persona,
        on_delete=models.RESTRICT,
        db_column="id_persona",
        related_name="profesor",
    )
    codigo = models.CharField(max_length=30, unique=True)
    profesion = models.CharField(max_length=120)
    especialidad = models.CharField(max_length=120)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "profesor"
        ordering = ["id_profesor"]
        verbose_name = "Profesor"
        verbose_name_plural = "Profesores"

    def save(self, *args, **kwargs):
        self.codigo = self.codigo.strip().upper()
        self.profesion = self.profesion.strip()
        self.especialidad = self.especialidad.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.codigo} - {self.persona.nombre}"


class Aprendiz(models.Model):
    id_aprendiz = models.AutoField(primary_key=True)
    persona = models.OneToOneField(
        Persona,
        on_delete=models.RESTRICT,
        db_column="id_persona",
        related_name="aprendiz",
    )
    correo_electronico = models.EmailField(max_length=150, unique=True)
    telefono = models.CharField(max_length=30, null=True, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "aprendiz"
        ordering = ["id_aprendiz"]
        verbose_name = "Aprendiz"
        verbose_name_plural = "Aprendices"

    def save(self, *args, **kwargs):
        self.correo_electronico = self.correo_electronico.strip().lower()
        if self.telefono is not None:
            self.telefono = self.telefono.strip() or None
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.persona.nombre} ({self.persona.documento})"


class Modalidad(models.Model):
    id_modalidad = models.AutoField(primary_key=True)
    codigo = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField()
    activa = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "modalidad"
        ordering = ["id_modalidad"]
        verbose_name = "Modalidad"
        verbose_name_plural = "Modalidades"

    def save(self, *args, **kwargs):
        self.codigo = self.codigo.strip().upper()
        self.nombre = self.nombre.strip()
        self.descripcion = self.descripcion.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre


class Curso(models.Model):
    id_curso = models.AutoField(primary_key=True)
    codigo = models.CharField(max_length=30, unique=True)
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField()
    duracion_horas = models.IntegerField(validators=[MinValueValidator(1)])
    modalidad = models.ForeignKey(
        Modalidad,
        on_delete=models.RESTRICT,
        db_column="id_modalidad",
        related_name="cursos",
    )
    profesor = models.ForeignKey(
        Profesor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_column="id_profesor",
        related_name="cursos",
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "curso"
        ordering = ["id_curso"]
        verbose_name = "Curso"
        verbose_name_plural = "Cursos"
        constraints = [
            CheckConstraint(
                condition=Q(duracion_horas__gt=0),
                name="chk_curso_duracion_positiva",
            ),
        ]

    def save(self, *args, **kwargs):
        self.codigo = self.codigo.strip().upper()
        self.nombre = self.nombre.strip()
        self.descripcion = self.descripcion.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


class Inscripcion(models.Model):
    class Estado(models.TextChoices):
        ACTIVA = "Activa", "Activa"
        FINALIZADA = "Finalizada", "Finalizada"
        CANCELADA = "Cancelada", "Cancelada"

    id_inscripcion = models.AutoField(primary_key=True)
    aprendiz = models.ForeignKey(
        Aprendiz,
        on_delete=models.RESTRICT,
        db_column="id_aprendiz",
        related_name="inscripciones",
    )
    curso = models.ForeignKey(
        Curso,
        on_delete=models.RESTRICT,
        db_column="id_curso",
        related_name="inscripciones",
    )
    fecha_inscripcion = models.DateField(default=timezone.localdate)
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.ACTIVA,
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "inscripcion"
        ordering = ["id_inscripcion"]
        verbose_name = "Inscripción"
        verbose_name_plural = "Inscripciones"
        constraints = [
            UniqueConstraint(
                fields=["aprendiz", "curso"],
                name="uq_inscripcion_aprendiz_curso",
            ),
            CheckConstraint(
                condition=Q(estado__in=["Activa", "Finalizada", "Cancelada"]),
                name="chk_inscripcion_estado_valido",
            ),
        ]

    def __str__(self):
        return f"{self.aprendiz.persona.documento} -> {self.curso.codigo} ({self.estado})"


class Calificacion(models.Model):
    id_calificacion = models.AutoField(primary_key=True)
    inscripcion = models.ForeignKey(
        Inscripcion,
        on_delete=models.CASCADE,
        db_column="id_inscripcion",
        related_name="calificaciones",
    )
    descripcion = models.CharField(max_length=150)
    valor = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.00")),
            MaxValueValidator(Decimal("5.00")),
        ],
    )
    fecha_registro = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "calificacion"
        ordering = ["id_calificacion"]
        verbose_name = "Calificación"
        verbose_name_plural = "Calificaciones"
        constraints = [
            CheckConstraint(
                condition=Q(valor__gte=Decimal("0.00")) & Q(valor__lte=Decimal("5.00")),
                name="chk_calificacion_valor_rango",
            ),
        ]

    def save(self, *args, **kwargs):
        self.descripcion = self.descripcion.strip()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.descripcion}: {self.valor}"
