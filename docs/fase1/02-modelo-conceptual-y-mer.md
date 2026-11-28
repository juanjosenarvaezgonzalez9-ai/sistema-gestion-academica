# 02. Modelo Conceptual y Modelo Entidad-Relación (MER)

## 1. Identificación de entidades a partir del sistema actual

A partir del análisis del código fuente en `modelos/`, `servicios/` y `main.py`, se identifican **siete (7) entidades principales** necesarias para representar de forma completa, normalizada y sin redundancias el dominio académico en una base de datos relacional:

| # | Entidad | Origen en el código Python | Justificación funcional en el modelo conceptual |
| :-: | :--- | :--- | :--- |
| 1 | **`Persona`** | `modelos/persona.py` (`Persona`) | Supertipo que centraliza la identidad civil y los atributos personales comunes (`documento`, `nombre`, `edad`). Evita duplicidad de datos personales cuando una persona interactúa con el sistema y garantiza la unicidad global del documento de identidad. |
| 2 | **`Profesor`** | `modelos/profesor.py` (`Profesor`) | Especialización de `Persona` que almacena exclusivamente atributos docentes (`codigo`, `profesion`, `especialidad`). Permite asignar cursos y controlar la autorización en el Portal del Profesor. |
| 3 | **`Aprendiz`** | `modelos/aprendiz.py` (`Aprendiz`) | Especialización de `Persona` que almacena la información de contacto del estudiante descompuesta en atributos atómicos (`correo_electronico`, `telefono`), habilitando su matrícula en múltiples cursos. |
| 4 | **`Modalidad`** | `modelos/modalidad.py` (`ModalidadCurso`, `FormacionTitulada`, `FormacionComplementaria`) | Entidad catálogo que representa los tipos de formación de un curso (`codigo`, `nombre`, `descripcion`, `activa`). Permite incorporar nuevas modalidades (como Formación Dual o Virtual) insertando registros sin modificar la estructura de `Curso`, preservando el principio OCP en base de datos. |
| 5 | **`Curso`** | `modelos/curso.py` (`Curso`) | Representa la oferta académica (`codigo`, `nombre`, `descripcion`, `duracion_horas`), vinculada obligatoriamente a una `Modalidad` y opcionalmente a un `Profesor` responsable. |
| 6 | **`Inscripcion`** | `modelos/inscripcion.py` (`Inscripcion`) | Entidad asociativa que resuelve la relación muchos a muchos (`N:M`) entre `Aprendiz` y `Curso`. Registra la `fecha_inscripcion`, el `estado` (`Activa`, `Finalizada`, `Cancelada`) y garantiza que un aprendiz no se inscriba dos veces en el mismo curso. |
| 7 | **`Calificacion`** | `modelos/calificacion.py` (`Calificacion`) | Entidad dependiente que registra cada evaluación individual (`descripcion`, `valor`, `fecha_registro`) asociada a una `Inscripcion` específica. Permite registrar 0, 3 o más notas y modificarlas de manera segura mediante un identificador único. |

### Entidades descartadas intencionalmente en esta fase

- **`ResultadoEvaluacion` / `RendimientoAcademico`:** en el código Python (`interfaces/evaluacion.py`, `servicios/evaluador_academico.py`) el promedio, el cumplimiento del mínimo de 3 notas y el estado (`Pendiente`, `Aprobado`, `Reprobado`) son **valores derivados**. No se modelan como entidad ni como columnas almacenadas en `Inscripcion` para evitar redundancia e inconsistencias cuando se agregan o modifican calificaciones; se obtienen mediante consultas SQL agregadas y/o lógica de negocio en `EvaluadorAcademico`.
- **`Usuario` / `Credencial` / `Rol`:** el aplicativo actual no implementa autenticación con contraseña ni gestión de sesiones (el Portal del Profesor valida el acceso por documento). No se introducen tablas especulativas fuera del alcance actual, dejando el esquema listo para extenderse en la fase de API REST si se requiere seguridad basada en tokens.

---

## 2. Relaciones y cardinalidades

### 2.1. Resolución de la relación muchos a muchos (`N:M`)

En el dominio académico, un **`Aprendiz`** puede inscribirse en cero, uno o muchos **`Cursos`**, y un **`Curso`** puede tener cero, uno o muchos **`Aprendices`** inscritos:

```text
Aprendiz (0..N) ─────────── (0..N) Curso
```

En el modelo relacional, una relación `N:M` no puede implementarse directamente. Se resuelve descomponiéndola en dos relaciones `1:N` mediante la entidad asociativa **`Inscripcion`**, la cual además posee atributos propios del vínculo (`fecha_inscripcion` y `estado`) y una restricción de unicidad sobre el par `(id_aprendiz, id_curso)`:

```text
Aprendiz (1) ────── (0..N) Inscripcion (0..N) ────── (1) Curso
```

### 2.2. Matriz completa de relaciones y cardinalidades

| Relación | Entidad origen | Entidad destino | Cardinalidad | Participación y regla de negocio |
| :--- | :--- | :--- | :---: | :--- |
| Especialización docente | `Persona` | `Profesor` | **1 : 0..1** (`1:1`) | Una persona puede tener como máximo un perfil de profesor; todo profesor corresponde obligatoriamente a exactamente una persona. |
| Especialización estudiantil | `Persona` | `Aprendiz` | **1 : 0..1** (`1:1`) | Una persona puede tener como máximo un perfil de aprendiz; todo aprendiz corresponde obligatoriamente a exactamente una persona. |
| Clasificación formativa | `Modalidad` | `Curso` | **1 : 0..N** (`1:N`) | Una modalidad puede clasificar cero, uno o muchos cursos; todo curso pertenece obligatoriamente a exactamente una modalidad. |
| Asignación docente | `Profesor` | `Curso` | **0..1 : 0..N** (`1:N` opcional) | Un profesor puede dictar cero, uno o muchos cursos; un curso puede crearse sin profesor asignado (`id_profesor IS NULL`) o tener exactamente un profesor asignado. |
| Matrícula del aprendiz | `Aprendiz` | `Inscripcion` | **1 : 0..N** (`1:N`) | Un aprendiz puede registrar cero, una o muchas inscripciones; cada inscripción pertenece obligatoriamente a exactamente un aprendiz. |
| Matrícula en curso | `Curso` | `Inscripcion` | **1 : 0..N** (`1:N`) | Un curso puede recibir cero, una o muchas inscripciones; cada inscripción corresponde obligatoriamente a exactamente un curso. El par `(id_aprendiz, id_curso)` es único. |
| Registro evaluativo | `Inscripcion` | `Calificacion` | **1 : 0..N** (`1:N`) | Una inscripción puede acumular cero, una o muchas calificaciones (3 o más para evaluación definitiva); cada calificación pertenece obligatoriamente a exactamente una inscripción. |

---

## 3. Diagrama Entidad-Relación (MER) en Mermaid

> Nota: Para exportar una versión visual en PNG/SVG mediante [dbdiagram.io](https://dbdiagram.io), se incluye también el archivo equivalente [`diagrama-mer.dbml`](./diagrama-mer.dbml).

```mermaid
erDiagram
    PERSONA {
        serial id_persona PK "Identificador unico de persona"
        varchar documento UK "Documento de identidad, max 30, NOT NULL"
        varchar nombre "Nombre completo, max 150, NOT NULL"
        smallint edad "Edad entre 1 y 120, NOT NULL"
        timestamp creado_en "Fecha de creacion, DEFAULT CURRENT_TIMESTAMP"
        timestamp actualizado_en "Ultima actualizacion, DEFAULT CURRENT_TIMESTAMP"
    }

    PROFESOR {
        serial id_profesor PK "Identificador unico de profesor"
        int id_persona FK, UK "Referencia 1 a 1 a PERSONA, NOT NULL"
        varchar codigo UK "Codigo institucional unico, max 30, NOT NULL"
        varchar profesion "Profesion del docente, max 120, NOT NULL"
        varchar especialidad "Area de especialidad, max 120, NOT NULL"
        timestamp creado_en "Fecha de creacion, DEFAULT CURRENT_TIMESTAMP"
        timestamp actualizado_en "Ultima actualizacion, DEFAULT CURRENT_TIMESTAMP"
    }

    APRENDIZ {
        serial id_aprendiz PK "Identificador unico de aprendiz"
        int id_persona FK, UK "Referencia 1 a 1 a PERSONA, NOT NULL"
        varchar correo_electronico UK "Correo electronico, max 150, NOT NULL"
        varchar telefono "Telefono de contacto, max 30, NULL"
        timestamp creado_en "Fecha de creacion, DEFAULT CURRENT_TIMESTAMP"
        timestamp actualizado_en "Ultima actualizacion, DEFAULT CURRENT_TIMESTAMP"
    }

    MODALIDAD {
        serial id_modalidad PK "Identificador unico de modalidad"
        varchar codigo UK "Codigo corto unico, max 30, NOT NULL"
        varchar nombre UK "Nombre de la modalidad, max 100, NOT NULL"
        text descripcion "Descripcion funcional, NOT NULL"
        boolean activa "Indica si esta vigente, DEFAULT TRUE"
        timestamp creado_en "Fecha de creacion, DEFAULT CURRENT_TIMESTAMP"
    }

    CURSO {
        serial id_curso PK "Identificador unico de curso"
        varchar codigo UK "Codigo unico de curso, max 30, NOT NULL"
        varchar nombre "Nombre del curso, max 150, NOT NULL"
        text descripcion "Descripcion del curso, NOT NULL"
        int duracion_horas "Duracion en horas mayor que 0, NOT NULL"
        int id_modalidad FK "Modalidad obligatoria, NOT NULL"
        int id_profesor FK "Profesor asignado opcional, NULL"
        timestamp creado_en "Fecha de creacion, DEFAULT CURRENT_TIMESTAMP"
        timestamp actualizado_en "Ultima actualizacion, DEFAULT CURRENT_TIMESTAMP"
    }

    INSCRIPCION {
        serial id_inscripcion PK "Identificador unico de inscripcion"
        int id_aprendiz FK "Aprendiz inscrito, NOT NULL, UK compuesto"
        int id_curso FK "Curso matriculado, NOT NULL, UK compuesto"
        date fecha_inscripcion "Fecha de inscripcion, DEFAULT CURRENT_DATE"
        varchar estado "Activa, Finalizada o Cancelada, NOT NULL"
        timestamp creado_en "Fecha de creacion, DEFAULT CURRENT_TIMESTAMP"
        timestamp actualizado_en "Ultima actualizacion, DEFAULT CURRENT_TIMESTAMP"
    }

    CALIFICACION {
        serial id_calificacion PK "Identificador unico de calificacion"
        int id_inscripcion FK "Inscripcion evaluada, NOT NULL"
        varchar descripcion "Concepto de evaluacion, max 150, NOT NULL"
        numeric valor "NUMERIC(3,2), rango 0.00 a 5.00, NOT NULL"
        timestamp fecha_registro "Fecha y hora de registro, DEFAULT CURRENT_TIMESTAMP"
        timestamp actualizado_en "Ultima actualizacion, DEFAULT CURRENT_TIMESTAMP"
    }

    PERSONA ||--o| PROFESOR : "puede tener perfil"
    PERSONA ||--o| APRENDIZ : "puede tener perfil"
    MODALIDAD ||--o{ CURSO : "clasifica"
    PROFESOR |o--o{ CURSO : "dicta"
    APRENDIZ ||--o{ INSCRIPCION : "realiza"
    CURSO ||--o{ INSCRIPCION : "recibe"
    INSCRIPCION ||--o{ CALIFICACION : "registra"
```

---

## 4. Trazabilidad entre clases Python y entidades del MER

| Clase Python actual | Entidad(es) en el MER | Cambio estructural respecto al modelo en memoria |
| :--- | :--- | :--- |
| `Persona` | `PERSONA` | Se materializa como tabla independiente con `id_persona` (PK) y `documento` (UNIQUE) para evitar duplicidad entre roles. |
| `Profesor` | `PROFESOR` (+ `PERSONA`) | Se enlaza `1:1` mediante `id_persona` (`UNIQUE`, `FK`) y adopta `id_profesor` como PK subrogada. |
| `Aprendiz` | `APRENDIZ` (+ `PERSONA`) | Se enlaza `1:1` mediante `id_persona` (`UNIQUE`, `FK`) y descompone `datos_contacto` en `correo_electronico` y `telefono`. |
| `ModalidadCurso` y subclases | `MODALIDAD` | Pasa de jerarquía de clases en código a tabla catálogo extensible (`Formación Titulada`, `Formación Complementaria`, etc.). |
| `Curso` | `CURSO` | Sustituye referencias de objetos en RAM por claves foráneas `id_modalidad` (`NOT NULL`) e `id_profesor` (`NULL`). |
| `Inscripcion` | `INSCRIPCION` | Reemplaza la clave de texto `"doc::codigo"` por `id_inscripcion` (PK) más restricción compuesta `UNIQUE (id_aprendiz, id_curso)`. |
| `Calificacion` | `CALIFICACION` | Deja de vivir en una lista embebida y elimina los campos redundantes `codigo_curso` y `documento_aprendiz`, referenciando únicamente a `id_inscripcion` (FK). |
