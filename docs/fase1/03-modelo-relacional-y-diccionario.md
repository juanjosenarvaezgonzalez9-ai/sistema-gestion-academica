# 03. Modelo Relacional y Diccionario de Datos (PostgreSQL)

## 1. Convenciones del modelo relacional

El modelo conceptual definido en [`02-modelo-conceptual-y-mer.md`](./02-modelo-conceptual-y-mer.md) se traduce a un esquema relacional diseñado específicamente para **PostgreSQL (versión 16+)** siguiendo estas convenciones:

- **Nomenclatura:** identificadores en `snake_case`, minúsculas y en singular para nombres de tablas (`persona`, `profesor`, `aprendiz`, `modalidad`, `curso`, `inscripcion`, `calificacion`).
- **Claves primarias (PK):** claves subrogadas enteras autoincrementales (`SERIAL`, equivalente a `INTEGER` respaldado por secuencia) con el formato `id_<tabla>`.
- **Claves foráneas (FK):** prefijo `id_<tabla_referenciada>`, respaldadas por restricciones explícitas `FOREIGN KEY` con reglas `ON DELETE` y `ON UPDATE` definidas según la semántica del negocio.
- **Unicidad insensible a mayúsculas:** para conservar la paridad exacta con las validaciones `.casefold()` implementadas en `GestionAcademica` para `profesor.codigo` y `curso.codigo`, se añaden índices únicos funcionales sobre `LOWER(codigo)`.
- **Validaciones de dominio (`CHECK`):** se replican en el motor de base de datos todas las invariantes de los modelos Python (`edad` entre 1 y 120, `duracion_horas > 0`, `valor` entre `0.00` y `5.00`, estados permitidos en `inscripcion` y rechazo de cadenas vacías o solo espacios mediante `btrim(...) <> ''`).
- **Trazabilidad:** columnas `creado_en` y `actualizado_en` (`TIMESTAMP`) con `DEFAULT CURRENT_TIMESTAMP`.

---

## 2. Esquema relacional en notación formal

- **`persona`**(<ins>`id_persona`</ins>, `documento` [UQ], `nombre`, `edad`, `creado_en`, `actualizado_en`)
- **`profesor`**(<ins>`id_profesor`</ins>, `id_persona` [FK -> `persona`, UQ], `codigo` [UQ], `profesion`, `especialidad`, `creado_en`, `actualizado_en`)
- **`aprendiz`**(<ins>`id_aprendiz`</ins>, `id_persona` [FK -> `persona`, UQ], `correo_electronico` [UQ], `telefono`, `creado_en`, `actualizado_en`)
- **`modalidad`**(<ins>`id_modalidad`</ins>, `codigo` [UQ], `nombre` [UQ], `descripcion`, `activa`, `creado_en`)
- **`curso`**(<ins>`id_curso`</ins>, `codigo` [UQ], `nombre`, `descripcion`, `duracion_horas`, `id_modalidad` [FK -> `modalidad`], `id_profesor` [FK -> `profesor`, NULL], `creado_en`, `actualizado_en`)
- **`inscripcion`**(<ins>`id_inscripcion`</ins>, `id_aprendiz` [FK -> `aprendiz`, UQ1], `id_curso` [FK -> `curso`, UQ1], `fecha_inscripcion`, `estado`, `creado_en`, `actualizado_en`)
- **`calificacion`**(<ins>`id_calificacion`</ins>, `id_inscripcion` [FK -> `inscripcion`], `descripcion`, `valor`, `fecha_registro`, `actualizado_en`)

---

## 3. Definición relacional en SQL (PostgreSQL)

El siguiente script DDL expresa de forma exacta las tablas, tipos nativos, restricciones, reglas de integridad referencial e índices recomendados para la fase de implementación:

```sql
-- ============================================================================
-- 1. Tabla: persona
-- ============================================================================
CREATE TABLE persona (
    id_persona     SERIAL       PRIMARY KEY,
    documento      VARCHAR(30)  NOT NULL,
    nombre         VARCHAR(150) NOT NULL,
    edad           SMALLINT     NOT NULL,
    creado_en      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_persona_documento UNIQUE (documento),
    CONSTRAINT chk_persona_documento_no_vacio CHECK (btrim(documento) <> ''),
    CONSTRAINT chk_persona_nombre_no_vacio    CHECK (btrim(nombre) <> ''),
    CONSTRAINT chk_persona_edad_rango         CHECK (edad BETWEEN 1 AND 120)
);

-- ============================================================================
-- 2. Tabla: profesor (especialización 1:1 de persona)
-- ============================================================================
CREATE TABLE profesor (
    id_profesor    SERIAL       PRIMARY KEY,
    id_persona     INTEGER      NOT NULL,
    codigo         VARCHAR(30)  NOT NULL,
    profesion      VARCHAR(120) NOT NULL,
    especialidad   VARCHAR(120) NOT NULL,
    creado_en      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_profesor_persona            UNIQUE (id_persona),
    CONSTRAINT uq_profesor_codigo             UNIQUE (codigo),
    CONSTRAINT fk_profesor_persona            FOREIGN KEY (id_persona)
        REFERENCES persona (id_persona)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_profesor_codigo_no_vacio   CHECK (btrim(codigo) <> ''),
    CONSTRAINT chk_profesor_profesion         CHECK (btrim(profesion) <> ''),
    CONSTRAINT chk_profesor_especialidad      CHECK (btrim(especialidad) <> '')
);

CREATE UNIQUE INDEX uq_profesor_codigo_lower
    ON profesor (LOWER(codigo));

-- ============================================================================
-- 3. Tabla: aprendiz (especialización 1:1 de persona)
-- ============================================================================
CREATE TABLE aprendiz (
    id_aprendiz        SERIAL       PRIMARY KEY,
    id_persona         INTEGER      NOT NULL,
    correo_electronico VARCHAR(150) NOT NULL,
    telefono           VARCHAR(30)  NULL,
    creado_en          TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en     TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_aprendiz_persona            UNIQUE (id_persona),
    CONSTRAINT uq_aprendiz_correo             UNIQUE (correo_electronico),
    CONSTRAINT fk_aprendiz_persona            FOREIGN KEY (id_persona)
        REFERENCES persona (id_persona)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_aprendiz_correo_valido     CHECK (
        btrim(correo_electronico) <> '' AND position('@' IN correo_electronico) > 1
    ),
    CONSTRAINT chk_aprendiz_telefono_no_vacio CHECK (
        telefono IS NULL OR btrim(telefono) <> ''
    )
);

-- ============================================================================
-- 4. Tabla: modalidad (catálogo extensible)
-- ============================================================================
CREATE TABLE modalidad (
    id_modalidad SERIAL       PRIMARY KEY,
    codigo       VARCHAR(30)  NOT NULL,
    nombre       VARCHAR(100) NOT NULL,
    descripcion  TEXT         NOT NULL,
    activa       BOOLEAN      NOT NULL DEFAULT TRUE,
    creado_en    TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_modalidad_codigo            UNIQUE (codigo),
    CONSTRAINT uq_modalidad_nombre            UNIQUE (nombre),
    CONSTRAINT chk_modalidad_codigo_no_vacio  CHECK (btrim(codigo) <> ''),
    CONSTRAINT chk_modalidad_nombre_no_vacio  CHECK (btrim(nombre) <> ''),
    CONSTRAINT chk_modalidad_desc_no_vacia    CHECK (btrim(descripcion) <> '')
);

-- ============================================================================
-- 5. Tabla: curso
-- ============================================================================
CREATE TABLE curso (
    id_curso       SERIAL       PRIMARY KEY,
    codigo         VARCHAR(30)  NOT NULL,
    nombre         VARCHAR(150) NOT NULL,
    descripcion    TEXT         NOT NULL,
    duracion_horas INTEGER      NOT NULL,
    id_modalidad   INTEGER      NOT NULL,
    id_profesor    INTEGER      NULL,
    creado_en      TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_curso_codigo                UNIQUE (codigo),
    CONSTRAINT fk_curso_modalidad             FOREIGN KEY (id_modalidad)
        REFERENCES modalidad (id_modalidad)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_curso_profesor              FOREIGN KEY (id_profesor)
        REFERENCES profesor (id_profesor)
        ON DELETE SET NULL
        ON UPDATE CASCADE,
    CONSTRAINT chk_curso_codigo_no_vacio      CHECK (btrim(codigo) <> ''),
    CONSTRAINT chk_curso_nombre_no_vacio      CHECK (btrim(nombre) <> ''),
    CONSTRAINT chk_curso_desc_no_vacia        CHECK (btrim(descripcion) <> ''),
    CONSTRAINT chk_curso_duracion_positiva    CHECK (duracion_horas > 0)
);

CREATE UNIQUE INDEX uq_curso_codigo_lower
    ON curso (LOWER(codigo));

CREATE INDEX idx_curso_id_modalidad ON curso (id_modalidad);
CREATE INDEX idx_curso_id_profesor  ON curso (id_profesor);

-- ============================================================================
-- 6. Tabla: inscripcion (resolución N:M entre aprendiz y curso)
-- ============================================================================
CREATE TABLE inscripcion (
    id_inscripcion    SERIAL      PRIMARY KEY,
    id_aprendiz       INTEGER     NOT NULL,
    id_curso          INTEGER     NOT NULL,
    fecha_inscripcion DATE        NOT NULL DEFAULT CURRENT_DATE,
    estado            VARCHAR(20) NOT NULL DEFAULT 'Activa',
    creado_en         TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en    TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_inscripcion_aprendiz_curso  UNIQUE (id_aprendiz, id_curso),
    CONSTRAINT fk_inscripcion_aprendiz        FOREIGN KEY (id_aprendiz)
        REFERENCES aprendiz (id_aprendiz)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_inscripcion_curso           FOREIGN KEY (id_curso)
        REFERENCES curso (id_curso)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT chk_inscripcion_estado         CHECK (
        estado IN ('Activa', 'Finalizada', 'Cancelada')
    )
);

CREATE INDEX idx_inscripcion_id_curso ON inscripcion (id_curso);

-- ============================================================================
-- 7. Tabla: calificacion
-- ============================================================================
CREATE TABLE calificacion (
    id_calificacion SERIAL        PRIMARY KEY,
    id_inscripcion  INTEGER       NOT NULL,
    descripcion     VARCHAR(150)  NOT NULL,
    valor           NUMERIC(3,2)  NOT NULL,
    fecha_registro  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en  TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_calificacion_inscripcion    FOREIGN KEY (id_inscripcion)
        REFERENCES inscripcion (id_inscripcion)
        ON DELETE CASCADE
        ON UPDATE CASCADE,
    CONSTRAINT chk_calificacion_desc_no_vacia CHECK (btrim(descripcion) <> ''),
    CONSTRAINT chk_calificacion_valor_rango   CHECK (valor >= 0.00 AND valor <= 5.00)
);

CREATE INDEX idx_calificacion_id_inscripcion ON calificacion (id_inscripcion);
```

---

## 4. Resumen de reglas de integridad referencial (`ON DELETE` / `ON UPDATE`)

| Tabla hija | Columna FK | Tabla padre | `ON DELETE` | `ON UPDATE` | Justificación técnica |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `profesor` | `id_persona` | `persona` | `RESTRICT` | `CASCADE` | Impide eliminar una persona mientras conserve un perfil docente activo. |
| `aprendiz` | `id_persona` | `persona` | `RESTRICT` | `CASCADE` | Impide eliminar una persona mientras conserve un perfil estudiantil activo. |
| `curso` | `id_modalidad` | `modalidad` | `RESTRICT` | `CASCADE` | Protege el catálogo: no se puede borrar una modalidad que clasifica cursos existentes (en su lugar se marca `activa = FALSE`). |
| `curso` | `id_profesor` | `profesor` | `SET NULL` | `CASCADE` | Un curso puede existir temporalmente sin profesor asignado (`"Sin asignar"`), evitando pérdida de cursos o inscripciones. |
| `inscripcion` | `id_aprendiz` | `aprendiz` | `RESTRICT` | `CASCADE` | Preserva el historial académico: impide eliminar un aprendiz que tiene inscripciones registradas. |
| `inscripcion` | `id_curso` | `curso` | `RESTRICT` | `CASCADE` | Preserva el historial académico: impide eliminar un curso con aprendices matriculados. |
| `calificacion` | `id_inscripcion` | `inscripcion` | `CASCADE` | `CASCADE` | Composición estricta: las calificaciones no tienen existencia independiente fuera de su inscripción. |

---

## 5. Diccionario de datos completo

### 5.1. Tabla `persona`

Almacena los datos de identificación básicos comunes a todas las personas registradas en el sistema (profesores y aprendices).

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_persona` | Identificador único autoincremental de la persona | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY`, autoincremental | PK |
| `documento` | Número de documento de identidad único en todo el sistema | `VARCHAR` | 30 | No | `NOT NULL`, `UNIQUE`, `CHECK (btrim(documento) <> '')` | N/A |
| `nombre` | Nombre completo de la persona | `VARCHAR` | 150 | No | `NOT NULL`, `CHECK (btrim(nombre) <> '')` | N/A |
| `edad` | Edad de la persona en años cumplidos | `SMALLINT` | 2 bytes | No | `NOT NULL`, `CHECK (edad BETWEEN 1 AND 120)` | N/A |
| `creado_en` | Fecha y hora de creación del registro | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última modificación del registro | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

---

### 5.2. Tabla `profesor`

Almacena el perfil docente asociado mediante relación `1:1` a un registro de `persona`.

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_profesor` | Identificador único autoincremental del profesor | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY`, autoincremental | PK |
| `id_persona` | Referencia a la persona correspondiente al profesor | `INTEGER` | 4 bytes | No | `NOT NULL`, `UNIQUE`, `FOREIGN KEY` -> `persona(id_persona)` (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`) | FK |
| `codigo` | Código institucional único del docente (ej. `PROF-01`) | `VARCHAR` | 30 | No | `NOT NULL`, `UNIQUE`, índice único `LOWER(codigo)`, `CHECK (btrim(codigo) <> '')` | N/A |
| `profesion` | Título profesional o formación base del docente | `VARCHAR` | 120 | No | `NOT NULL`, `CHECK (btrim(profesion) <> '')` | N/A |
| `especialidad` | Área de especialidad académica o técnica del docente | `VARCHAR` | 120 | No | `NOT NULL`, `CHECK (btrim(especialidad) <> '')` | N/A |
| `creado_en` | Fecha y hora de creación del perfil docente | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última modificación del perfil docente | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

---

### 5.3. Tabla `aprendiz`

Almacena el perfil estudiantil asociado mediante relación `1:1` a un registro de `persona`, descomponiendo el contacto en columnas atómicas.

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_aprendiz` | Identificador único autoincremental del aprendiz | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY`, autoincremental | PK |
| `id_persona` | Referencia a la persona correspondiente al aprendiz | `INTEGER` | 4 bytes | No | `NOT NULL`, `UNIQUE`, `FOREIGN KEY` -> `persona(id_persona)` (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`) | FK |
| `correo_electronico` | Correo electrónico principal de contacto del aprendiz | `VARCHAR` | 150 | No | `NOT NULL`, `UNIQUE`, `CHECK (btrim(correo_electronico) <> '' AND position('@' IN correo_electronico) > 1)` | N/A |
| `telefono` | Número telefónico o celular de contacto del aprendiz | `VARCHAR` | 30 | Sí | `CHECK (telefono IS NULL OR btrim(telefono) <> '')` | N/A |
| `creado_en` | Fecha y hora de creación del perfil de aprendiz | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última modificación del perfil | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

---

### 5.4. Tabla `modalidad`

Catálogo maestro de modalidades formativas aplicables a los cursos (inicialmente *Formación Titulada* y *Formación Complementaria*, extensible sin cambios de esquema).

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_modalidad` | Identificador único autoincremental de la modalidad | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY`, autoincremental | PK |
| `codigo` | Código técnico único de la modalidad (ej. `TITULADA`) | `VARCHAR` | 30 | No | `NOT NULL`, `UNIQUE`, `CHECK (btrim(codigo) <> '')` | N/A |
| `nombre` | Nombre descriptivo de la modalidad (ej. `Formación Titulada`) | `VARCHAR` | 100 | No | `NOT NULL`, `UNIQUE`, `CHECK (btrim(nombre) <> '')` | N/A |
| `descripcion` | Explicación detallada del propósito y alcance de la modalidad | `TEXT` | Variable | No | `NOT NULL`, `CHECK (btrim(descripcion) <> '')` | N/A |
| `activa` | Bandera que indica si la modalidad está habilitada para nuevos cursos | `BOOLEAN` | 1 byte | No | `NOT NULL`, `DEFAULT TRUE` | N/A |
| `creado_en` | Fecha y hora de creación de la modalidad en el catálogo | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

---

### 5.5. Tabla `curso`

Almacena los cursos académicos ofertados, su modalidad obligatoria y el profesor asignado (opcional inicialmente).

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_curso` | Identificador único autoincremental del curso | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY`, autoincremental | PK |
| `codigo` | Código único del curso (ej. `CUR-01`) | `VARCHAR` | 30 | No | `NOT NULL`, `UNIQUE`, índice único `LOWER(codigo)`, `CHECK (btrim(codigo) <> '')` | N/A |
| `nombre` | Nombre oficial del curso o programa | `VARCHAR` | 150 | No | `NOT NULL`, `CHECK (btrim(nombre) <> '')` | N/A |
| `descripcion` | Descripción general de objetivos y contenidos del curso | `TEXT` | Variable | No | `NOT NULL`, `CHECK (btrim(descripcion) <> '')` | N/A |
| `duracion_horas` | Intensidad horaria total del curso en horas | `INTEGER` | 4 bytes | No | `NOT NULL`, `CHECK (duracion_horas > 0)` | N/A |
| `id_modalidad` | Referencia a la modalidad formativa a la que pertenece el curso | `INTEGER` | 4 bytes | No | `NOT NULL`, `FOREIGN KEY` -> `modalidad(id_modalidad)` (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`), indexada | FK |
| `id_profesor` | Referencia al profesor responsable asignado al curso | `INTEGER` | 4 bytes | Sí | `FOREIGN KEY` -> `profesor(id_profesor)` (`ON DELETE SET NULL`, `ON UPDATE CASCADE`), indexada | FK |
| `creado_en` | Fecha y hora de creación del curso | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última actualización del curso | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

---

### 5.6. Tabla `inscripcion`

Tabla asociativa que materializa la relación muchos a muchos entre `aprendiz` y `curso`, garantizando una única inscripción por par `(aprendiz, curso)`.

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_inscripcion` | Identificador único autoincremental de la inscripción | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY`, autoincremental | PK |
| `id_aprendiz` | Referencia al aprendiz inscrito | `INTEGER` | 4 bytes | No | `NOT NULL`, `FOREIGN KEY` -> `aprendiz(id_aprendiz)` (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`), parte de `UNIQUE (id_aprendiz, id_curso)` | FK |
| `id_curso` | Referencia al curso en el cual se inscribe el aprendiz | `INTEGER` | 4 bytes | No | `NOT NULL`, `FOREIGN KEY` -> `curso(id_curso)` (`ON DELETE RESTRICT`, `ON UPDATE CASCADE`), parte de `UNIQUE (id_aprendiz, id_curso)`, indexada | FK |
| `fecha_inscripcion` | Fecha calendario en la que se formalizó la matrícula | `DATE` | 4 bytes | No | `NOT NULL`, `DEFAULT CURRENT_DATE` | N/A |
| `estado` | Estado del ciclo de vida administrativo de la matrícula | `VARCHAR` | 20 | No | `NOT NULL`, `DEFAULT 'Activa'`, `CHECK (estado IN ('Activa', 'Finalizada', 'Cancelada'))` | N/A |
| `creado_en` | Fecha y hora de registro de la inscripción en base de datos | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última modificación de la inscripción | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |

---

### 5.7. Tabla `calificacion`

Almacena las evaluaciones individuales obtenidas dentro de una inscripción específica. Soporta cero, tres o más calificaciones por inscripción y cálculo dinámico del rendimiento académico.

| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Tipo de clave |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| `id_calificacion` | Identificador único autoincremental de la calificación | `SERIAL` (`INTEGER`) | 4 bytes | No | `PRIMARY KEY`, autoincremental | PK |
| `id_inscripcion` | Referencia a la inscripción a la cual pertenece la calificación | `INTEGER` | 4 bytes | No | `NOT NULL`, `FOREIGN KEY` -> `inscripcion(id_inscripcion)` (`ON DELETE CASCADE`, `ON UPDATE CASCADE`), indexada | FK |
| `descripcion` | Nombre o concepto de la actividad evaluada (ej. `Parcial 1`, `Taller 1`) | `VARCHAR` | 150 | No | `NOT NULL`, `CHECK (btrim(descripcion) <> '')` | N/A |
| `valor` | Nota numérica exacta en escala de `0.00` a `5.00` | `NUMERIC` | `(3,2)` | No | `NOT NULL`, `CHECK (valor >= 0.00 AND valor <= 5.00)` | N/A |
| `fecha_registro` | Fecha y hora en que se registró originalmente la nota | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
| `actualizado_en` | Fecha y hora de la última modificación de la nota o descripción | `TIMESTAMP` | 8 bytes | No | `NOT NULL`, `DEFAULT CURRENT_TIMESTAMP` | N/A |
