# 02. Modelo conceptual y Modelo Entidad-Relación (MER)

## Entidades identificadas

A partir de las clases y reglas que vimos en el código Python, definimos **7 entidades** para cubrir todo el funcionamiento del sistema sin duplicar información:

- **`Persona`**: reúne los datos básicos comunes (`documento`, `nombre` y `edad`). La separamos en su propia entidad para que cada documento exista una sola vez en todo el sistema, evitando el problema actual donde un profesor y un aprendiz podían duplicar el mismo documento en repositorios distintos.
- **`Profesor`**: guarda únicamente lo propio del docente (`codigo`, `profesion` y `especialidad`) y se conecta 1 a 1 con `Persona`.
- **`Aprendiz`**: también se conecta 1 a 1 con `Persona` y guarda los datos de contacto separados en `correo_electronico` y `telefono`, en lugar de tenerlos pegados en un solo campo como pasa ahora en `main.py`.
- **`Modalidad`**: representa el catálogo de modalidades de los cursos (`Formación Titulada`, `Formación Complementaria`, etc.) con su `codigo`, `nombre`, `descripcion` y si está `activa`. Así podemos agregar nuevas modalidades insertando una fila en la tabla sin cambiar la estructura de `Curso`.
- **`Curso`**: almacena `codigo`, `nombre`, `descripcion` y `duracion_horas`, asociado obligatoriamente a una `Modalidad` y de forma opcional a un `Profesor`.
- **`Inscripcion`**: resuelve la relación muchos a muchos entre `Aprendiz` y `Curso`. Guarda `fecha_inscripcion` y `estado` (`Activa`, `Finalizada` o `Cancelada`) y bloquea que un aprendiz se inscriba dos veces al mismo curso.
- **`Calificacion`**: almacena cada evaluación individual (`descripcion`, `valor` entre `0.00` y `5.00` y `fecha_registro`) asociada a una `Inscripcion`.

### Qué dejamos fuera a propósito

No creamos una entidad ni columnas guardadas para el promedio o el estado académico (`Pendiente`, `Aprobado`, `Reprobado`), porque esos valores se calculan a partir de las notas registradas en `Calificacion`. Tampoco agregamos tablas de usuarios o contraseñas todavía, ya que el código actual no tiene login con credenciales; más adelante, cuando construyamos la API REST, se podrá sumar esa parte sin alterar estas 7 entidades.

## Relaciones y cardinalidades

El punto central del modelo es la relación **muchos a muchos (`N:M`)** entre `Aprendiz` y `Curso`: un aprendiz puede matricularse en varios cursos y un curso puede tener muchos aprendices. Como en una base de datos relacional no se puede crear una relación `N:M` directa, la resolvemos con la entidad intermedia **`Inscripcion`**, que parte el vínculo en dos relaciones `1:N` y asegura que la combinación `(id_aprendiz, id_curso)` no se repita.

Las relaciones completas del modelo quedan así:

| Relación | Cardinalidad | Explicación |
| :--- | :---: | :--- |
| `Persona` — `Profesor` | `1 : 0..1` (1:1) | Una persona puede tener como máximo un perfil de profesor, y todo profesor corresponde a una sola persona. |
| `Persona` — `Aprendiz` | `1 : 0..1` (1:1) | Una persona puede tener como máximo un perfil de aprendiz, y todo aprendiz corresponde a una sola persona. |
| `Modalidad` — `Curso` | `1 : 0..N` (1:N) | Una modalidad agrupa cero o muchos cursos; cada curso tiene obligatoriamente una sola modalidad. |
| `Profesor` — `Curso` | `0..1 : 0..N` (1:N) | Un profesor puede dictar cero o varios cursos; un curso puede crearse sin profesor asignado o tener uno solo. |
| `Aprendiz` — `Inscripcion` | `1 : 0..N` (1:N) | Un aprendiz puede tener cero o muchas inscripciones; cada inscripción pertenece a un único aprendiz. |
| `Curso` — `Inscripcion` | `1 : 0..N` (1:N) | Un curso puede recibir cero o muchas inscripciones; cada inscripción corresponde a un único curso. |
| `Inscripcion` — `Calificacion` | `1 : 0..N` (1:N) | Una inscripción puede tener cero, una o varias notas (3 o más para definir aprobación); cada nota pertenece a una sola inscripción. |

## Diagrama Entidad-Relación (MER)

```mermaid
erDiagram
    PERSONA {
        serial id_persona PK "ID unico de persona"
        varchar documento UK "Documento de identidad, max 30, NOT NULL"
        varchar nombre "Nombre completo, max 150, NOT NULL"
        smallint edad "Edad entre 1 y 120, NOT NULL"
        timestamp creado_en "Fecha de creacion"
        timestamp actualizado_en "Ultima actualizacion"
    }

    PROFESOR {
        serial id_profesor PK "ID unico de profesor"
        int id_persona FK, UK "Referencia 1 a 1 a PERSONA, NOT NULL"
        varchar codigo UK "Codigo institucional unico, max 30, NOT NULL"
        varchar profesion "Profesion del docente, max 120, NOT NULL"
        varchar especialidad "Especialidad del docente, max 120, NOT NULL"
        timestamp creado_en "Fecha de creacion"
        timestamp actualizado_en "Ultima actualizacion"
    }

    APRENDIZ {
        serial id_aprendiz PK "ID unico de aprendiz"
        int id_persona FK, UK "Referencia 1 a 1 a PERSONA, NOT NULL"
        varchar correo_electronico UK "Correo de contacto, max 150, NOT NULL"
        varchar telefono "Telefono opcional, max 30, NULL"
        timestamp creado_en "Fecha de creacion"
        timestamp actualizado_en "Ultima actualizacion"
    }

    MODALIDAD {
        serial id_modalidad PK "ID unico de modalidad"
        varchar codigo UK "Codigo corto unico, max 30, NOT NULL"
        varchar nombre UK "Nombre de modalidad, max 100, NOT NULL"
        text descripcion "Descripcion de la modalidad, NOT NULL"
        boolean activa "Indica si esta vigente, DEFAULT TRUE"
        timestamp creado_en "Fecha de creacion"
    }

    CURSO {
        serial id_curso PK "ID unico de curso"
        varchar codigo UK "Codigo unico de curso, max 30, NOT NULL"
        varchar nombre "Nombre del curso, max 150, NOT NULL"
        text descripcion "Descripcion del curso, NOT NULL"
        int duracion_horas "Horas totales mayor que 0, NOT NULL"
        int id_modalidad FK "Modalidad obligatoria, NOT NULL"
        int id_profesor FK "Profesor asignado opcional, NULL"
        timestamp creado_en "Fecha de creacion"
        timestamp actualizado_en "Ultima actualizacion"
    }

    INSCRIPCION {
        serial id_inscripcion PK "ID unico de inscripcion"
        int id_aprendiz FK "Aprendiz inscrito, NOT NULL, UK compuesto"
        int id_curso FK "Curso matriculado, NOT NULL, UK compuesto"
        date fecha_inscripcion "Fecha de matricula, DEFAULT CURRENT_DATE"
        varchar estado "Activa, Finalizada o Cancelada, NOT NULL"
        timestamp creado_en "Fecha de creacion"
        timestamp actualizado_en "Ultima actualizacion"
    }

    CALIFICACION {
        serial id_calificacion PK "ID unico de calificacion"
        int id_inscripcion FK "Inscripcion evaluada, NOT NULL"
        varchar descripcion "Concepto de evaluacion, max 150, NOT NULL"
        numeric valor "NUMERIC(3,2), rango 0.00 a 5.00, NOT NULL"
        timestamp fecha_registro "Fecha y hora de registro"
        timestamp actualizado_en "Ultima actualizacion"
    }

    PERSONA ||--o| PROFESOR : "puede tener perfil"
    PERSONA ||--o| APRENDIZ : "puede tener perfil"
    MODALIDAD ||--o{ CURSO : "clasifica"
    PROFESOR |o--o{ CURSO : "dicta"
    APRENDIZ ||--o{ INSCRIPCION : "realiza"
    CURSO ||--o{ INSCRIPCION : "recibe"
    INSCRIPCION ||--o{ CALIFICACION : "registra"
```

## Cómo se mapea el código Python al MER

Al pasar de memoria a base de datos hicimos cuatro ajustes claros sobre las clases originales:

1. `Persona` deja de ser solo una clase abstracta y pasa a tener su propia tabla para unificar `documento`, `nombre` y `edad` entre profesores y aprendices.
2. En `Aprendiz` partimos `datos_contacto` en `correo_electronico` y `telefono`.
3. `ModalidadCurso` y sus subclases pasan a la tabla catálogo `MODALIDAD`, mientras que `Curso` reemplaza las referencias a objetos en RAM por `id_modalidad` e `id_profesor`.
4. `Calificacion` sale de la lista interna de `Inscripcion` para convertirse en tabla propia y deja de repetir `codigo_curso` y `documento_aprendiz`, conectándose solo con `id_inscripcion`.
