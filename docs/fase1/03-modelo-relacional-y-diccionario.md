# 03. Modelo relacional y diccionario de datos (PostgreSQL)

## Paso del modelo conceptual al modelo relacional

Para llevar las 7 entidades del MER a **PostgreSQL** usamos nombres de tabla en minúsculas, singular y `snake_case` (`persona`, `profesor`, `aprendiz`, `modalidad`, `curso`, `inscripcion` y `calificacion`).

Cada tabla lleva un identificador entero autoincremental (`SERIAL`) como clave primaria, mientras que los códigos propios del negocio (`documento`, `codigo` de profesor, `codigo` de curso y `correo_electronico`) se protegen con restricciones `UNIQUE`. En las columnas que tienen reglas en el código Python actual también agregamos restricciones `CHECK` directamente en PostgreSQL: edad entre 1 y 120, duración en horas mayor a 0, notas entre `0.00` y `5.00` y estados válidos de inscripción.

Además sumamos marcas de fecha (`creado_en`, `actualizado_en`) con `DEFAULT CURRENT_TIMESTAMP` para saber cuándo se creó o editó cada registro, algo que nos va a servir bastante cuando construyamos la API REST. En el caso de los códigos de `profesor` y `curso`, como en Python se comparan sin distinguir mayúsculas (`CUR-01` igual a `cur-01`), al guardarlos desde el repositorio los normalizaremos en mayúsculas para que el `UNIQUE` cubra ambos casos sin complicar el esquema.

### Esquema relacional resumido

- `persona` (**`id_persona`**, `documento` [UNIQUE], `nombre`, `edad`, `creado_en`, `actualizado_en`)
- `profesor` (**`id_profesor`**, `id_persona` [FK -> `persona`, UNIQUE], `codigo` [UNIQUE], `profesion`, `especialidad`, `creado_en`, `actualizado_en`)
- `aprendiz` (**`id_aprendiz`**, `id_persona` [FK -> `persona`, UNIQUE], `correo_electronico` [UNIQUE], `telefono`, `creado_en`, `actualizado_en`)
- `modalidad` (**`id_modalidad`**, `codigo` [UNIQUE], `nombre` [UNIQUE], `descripcion`, `activa`, `creado_en`)
- `curso` (**`id_curso`**, `codigo` [UNIQUE], `nombre`, `descripcion`, `duracion_horas`, `id_modalidad` [FK -> `modalidad`], `id_profesor` [FK -> `profesor`, NULL], `creado_en`, `actualizado_en`)
- `inscripcion` (**`id_inscripcion`**, `id_aprendiz` [FK -> `aprendiz`], `id_curso` [FK -> `curso`], `fecha_inscripcion`, `estado`, `creado_en`, `actualizado_en`) — con `UNIQUE (id_aprendiz, id_curso)`
- `calificacion` (**`id_calificacion`**, `id_inscripcion` [FK -> `inscripcion`], `descripcion`, `valor`, `fecha_registro`, `actualizado_en`)

## Script SQL de referencia (PostgreSQL)

```sql
CREATE TABLE persona (
    id_persona     SERIAL       PRIMARY KEY,
    documento      VARCHAR(30)  NOT NULL UNIQUE,
    nombre         VARCHAR(150) NOT NULL,
    edad           SMALLINT     NOT NULL CHECK (edad BETWEEN 1 AND 120),
    creado_en      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE profesor (
    id_profesor    SERIAL       PRIMARY KEY,
    id_persona     INTEGER      NOT NULL UNIQUE,
    codigo         VARCHAR(30)  NOT NULL UNIQUE,
    profesion      VARCHAR(120) NOT NULL,
    especialidad   VARCHAR(120) NOT NULL,
    creado_en      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_profesor_persona FOREIGN KEY (id_persona)
        REFERENCES persona (id_persona)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE TABLE aprendiz (
    id_aprendiz        SERIAL       PRIMARY KEY,
    id_persona         INTEGER      NOT NULL UNIQUE,
    correo_electronico VARCHAR(150) NOT NULL UNIQUE,
    telefono           VARCHAR(30)  NULL,
    creado_en          TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_aprendiz_persona FOREIGN KEY (id_persona)
        REFERENCES persona (id_persona)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE TABLE modalidad (
    id_modalidad SERIAL       PRIMARY KEY,
    codigo       VARCHAR(30)  NOT NULL UNIQUE,
    nombre       VARCHAR(100) NOT NULL UNIQUE,
    descripcion  TEXT         NOT NULL,
    activa       BOOLEAN      NOT NULL DEFAULT TRUE,
    creado_en    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE curso (
    id_curso       SERIAL       PRIMARY KEY,
    codigo         VARCHAR(30)  NOT NULL UNIQUE,
    nombre         VARCHAR(150) NOT NULL,
    descripcion    TEXT         NOT NULL,
    duracion_horas INTEGER      NOT NULL CHECK (duracion_horas > 0),
    id_modalidad   INTEGER      NOT NULL,
    id_profesor    INTEGER      NULL,
    creado_en      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_curso_modalidad FOREIGN KEY (id_modalidad)
        REFERENCES modalidad (id_modalidad)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_curso_profesor FOREIGN KEY (id_profesor)
        REFERENCES profesor (id_profesor)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

CREATE TABLE inscripcion (
    id_inscripcion    SERIAL      PRIMARY KEY,
    id_aprendiz       INTEGER     NOT NULL,
    id_curso          INTEGER     NOT NULL,
    fecha_inscripcion DATE        NOT NULL DEFAULT CURRENT_DATE,
    estado            VARCHAR(20) NOT NULL DEFAULT 'Activa'
                      CHECK (estado IN ('Activa', 'Finalizada', 'Cancelada')),
    creado_en         TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en    TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_inscripcion_aprendiz_curso UNIQUE (id_aprendiz, id_curso),
    CONSTRAINT fk_inscripcion_aprendiz FOREIGN KEY (id_aprendiz)
        REFERENCES aprendiz (id_aprendiz)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_inscripcion_curso FOREIGN KEY (id_curso)
        REFERENCES curso (id_curso)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE TABLE calificacion (
    id_calificacion SERIAL        PRIMARY KEY,
    id_inscripcion  INTEGER       NOT NULL,
    descripcion     VARCHAR(150)  NOT NULL,
    valor           NUMERIC(3,2)  NOT NULL CHECK (valor >= 0.00 AND valor <= 5.00),
    fecha_registro  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_calificacion_inscripcion FOREIGN KEY (id_inscripcion)
        REFERENCES inscripcion (id_inscripcion)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- Índices básicos sobre claves foráneas frecuentes en consultas
CREATE INDEX idx_curso_id_modalidad ON curso (id_modalidad);
CREATE INDEX idx_curso_id_profesor  ON curso (id_profesor);
CREATE INDEX idx_inscripcion_id_curso ON inscripcion (id_curso);
CREATE INDEX idx_calificacion_id_inscripcion ON calificacion (id_inscripcion);
```

## Reglas de integridad referencial (`ON DELETE` y `ON UPDATE`)

En todas las relaciones usamos `ON UPDATE CASCADE` y elegimos `ON DELETE` según lo que tiene sentido para el negocio:

- **`RESTRICT`** en `profesor.id_persona`, `aprendiz.id_persona`, `curso.id_modalidad`, `inscripcion.id_aprendiz` e `inscripcion.id_curso`: así evitamos borrar por accidente una persona, una modalidad, un aprendiz o un curso que todavía tiene registros académicos asociados.
- **`SET NULL`** en `curso.id_profesor`: un curso puede existir sin profesor asignado (tal como pasa hoy cuando el sistema muestra `"Sin asignar"`), así que desvincular o eliminar un docente no borra el curso ni sus inscripciones.
- **`CASCADE`** en `calificacion.id_inscripcion`: las calificaciones solo tienen sentido dentro de una inscripción; si se elimina una inscripción de prueba o cancelada sin historial, sus notas se eliminan junto con ella.

## Diccionario de datos

### Tabla `persona`

Guarda la información personal básica compartida por profesores y aprendices.

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_persona` | Identificador único autoincremental de la persona | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY` | PK |
| `documento` | Número de documento de identidad único en todo el sistema | `VARCHAR` | 30 | No | `NOT NULL`, `UNIQUE` | N/A |
| `nombre` | Nombre completo de la persona | `VARCHAR` | 150 | No | `NOT NULL` | N/A |
| `edad` | Edad de la persona en años | `SMALLINT` | 2 bytes | No | `NOT NULL`, `CHECK (edad BETWEEN 1 AND 120)` | N/A |
| `creado_en` | Fecha y hora de creación del registro | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última actualización | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

### Tabla `profesor`

Guarda los datos propios del perfil docente vinculados 1 a 1 con `persona`.

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_profesor` | Identificador único autoincremental del profesor | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY` | PK |
| `id_persona` | Referencia a la persona correspondiente al profesor | `INTEGER` | 4 bytes | No | `NOT NULL`, `UNIQUE`, `FK -> persona(id_persona)` (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`) | FK |
| `codigo` | Código institucional único del docente (ej. `PROF-01`) | `VARCHAR` | 30 | No | `NOT NULL`, `UNIQUE` | N/A |
| `profesion` | Título o profesión del docente | `VARCHAR` | 120 | No | `NOT NULL` | N/A |
| `especialidad` | Área de especialidad del docente | `VARCHAR` | 120 | No | `NOT NULL` | N/A |
| `creado_en` | Fecha y hora de creación del registro | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última actualización | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

### Tabla `aprendiz`

Guarda los datos de contacto del estudiante vinculados 1 a 1 con `persona`.

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_aprendiz` | Identificador único autoincremental del aprendiz | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY` | PK |
| `id_persona` | Referencia a la persona correspondiente al aprendiz | `INTEGER` | 4 bytes | No | `NOT NULL`, `UNIQUE`, `FK -> persona(id_persona)` (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`) | FK |
| `correo_electronico` | Correo electrónico principal del aprendiz | `VARCHAR` | 150 | No | `NOT NULL`, `UNIQUE` | N/A |
| `telefono` | Número telefónico o celular de contacto | `VARCHAR` | 30 | Sí | Ninguna adicional | N/A |
| `creado_en` | Fecha y hora de creación del registro | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última actualización | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

### Tabla `modalidad`

Catálogo de modalidades de formación aplicables a los cursos.

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_modalidad` | Identificador único autoincremental de la modalidad | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY` | PK |
| `codigo` | Código corto único de la modalidad (ej. `TITULADA`) | `VARCHAR` | 30 | No | `NOT NULL`, `UNIQUE` | N/A |
| `nombre` | Nombre de la modalidad (ej. `Formación Titulada`) | `VARCHAR` | 100 | No | `NOT NULL`, `UNIQUE` | N/A |
| `descripcion` | Descripción del propósito y alcance de la modalidad | `TEXT` | Variable | No | `NOT NULL` | N/A |
| `activa` | Indica si la modalidad está disponible para nuevos cursos | `BOOLEAN` | 1 byte | No | `NOT NULL`, `DEFAULT TRUE` | N/A |
| `creado_en` | Fecha y hora de creación en el catálogo | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

### Tabla `curso`

Guarda los cursos ofertados, su modalidad obligatoria y el profesor asignado si ya tiene uno.

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_curso` | Identificador único autoincremental del curso | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY` | PK |
| `codigo` | Código único del curso (ej. `CUR-01`) | `VARCHAR` | 30 | No | `NOT NULL`, `UNIQUE` | N/A |
| `nombre` | Nombre del curso o programa | `VARCHAR` | 150 | No | `NOT NULL` | N/A |
| `descripcion` | Descripción general del curso | `TEXT` | Variable | No | `NOT NULL` | N/A |
| `duracion_horas` | Duración total del curso en horas | `INTEGER` | 4 bytes | No | `NOT NULL`, `CHECK (duracion_horas > 0)` | N/A |
| `id_modalidad` | Modalidad a la que pertenece el curso | `INTEGER` | 4 bytes | No | `NOT NULL`, `FK -> modalidad(id_modalidad)` (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`) | FK |
| `id_profesor` | Profesor asignado al curso | `INTEGER` | 4 bytes | Sí | `FK -> profesor(id_profesor)` (`ON DELETE SET NULL`, `ON UPDATE CASCADE`) | FK |
| `creado_en` | Fecha y hora de creación del curso | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última actualización | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

### Tabla `inscripcion`

Tabla intermedia que une a cada aprendiz con los cursos en los que se matricula.

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_inscripcion` | Identificador único autoincremental de la inscripción | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY` | PK |
| `id_aprendiz` | Aprendiz matriculado | `INTEGER` | 4 bytes | No | `NOT NULL`, `FK -> aprendiz(id_aprendiz)` (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`), parte de `UNIQUE (id_aprendiz, id_curso)` | FK |
| `id_curso` | Curso en el que se matricula el aprendiz | `INTEGER` | 4 bytes | No | `NOT NULL`, `FK -> curso(id_curso)` (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`), parte de `UNIQUE (id_aprendiz, id_curso)` | FK |
| `fecha_inscripcion` | Fecha en la que se registró la matrícula | `DATE` | 4 bytes | No | `NOT NULL`, `DEFAULT CURRENT_DATE` | N/A |
| `estado` | Estado administrativo de la inscripción | `VARCHAR` | 20 | No | `NOT NULL`, `DEFAULT 'Activa'`, `CHECK (estado IN ('Activa', 'Finalizada', 'Cancelada'))` | N/A |
| `creado_en` | Fecha y hora de creación del registro | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última actualización | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

### Tabla `calificacion`

Guarda cada nota registrada dentro de una inscripción.

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_calificacion` | Identificador único autoincremental de la calificación | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY` | PK |
| `id_inscripcion` | Inscripción a la que corresponde la calificación | `INTEGER` | 4 bytes | No | `NOT NULL`, `FK -> inscripcion(id_inscripcion)` (`ON DELETE CASCADE`, `ON UPDATE CASCADE`) | FK |
| `descripcion` | Nombre o concepto de la actividad evaluada (ej. `Parcial 1`, `Taller 1`) | `VARCHAR` | 150 | No | `NOT NULL` | N/A |
| `valor` | Nota numérica exacta entre `0.00` y `5.00` | `NUMERIC` | `(3,2)` | No | `NOT NULL`, `CHECK (valor >= 0.00 AND valor <= 5.00)` | N/A |
| `fecha_registro` | Fecha y hora en que se registró la calificación | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última modificación de la nota | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
