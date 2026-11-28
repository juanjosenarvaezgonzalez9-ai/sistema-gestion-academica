# 04. Análisis de Normalización (1FN, 2FN y 3FN)

## 1. Objetivo de la normalización

La normalización busca estructurar las relaciones del esquema PostgreSQL de modo que cada dato relevante se almacene en un único lugar lógico, eliminando redundancias innecesarias y previniendo tres tipos clásicos de anomalías:

- **Anomalía de inserción:** imposibilidad de registrar un hecho válido sin disponer de datos ajenos a él (por ejemplo, no poder crear una nueva modalidad sin crear antes un curso).
- **Anomalía de actualización:** necesidad de modificar el mismo dato en múltiples filas, con riesgo de inconsistencias parciales (por ejemplo, cambiar el nombre de un aprendiz o la descripción de una modalidad).
- **Anomalía de eliminación:** pérdida accidental de información útil al borrar otro registro relacionado (por ejemplo, perder la definición de una modalidad al eliminar el último curso que la usaba).

A continuación se demuestra paso a paso cómo el modelo propuesto cumple rigurosamente la **Primera (1FN)**, **Segunda (2FN)** y **Tercera Forma Normal (3FN)**, contrastándolo directamente con situaciones detectadas en la implementación actual en memoria.

---

## 2. Primera Forma Normal (1FN)

### Regla
Una relación está en **1FN** si y solo si:
1. Todos sus atributos contienen únicamente valores **atómicos** (indivisibles, sin concatenaciones multivaluadas).
2. No existen **grupos repetitivos** ni arreglos embebidos en una fila.
3. Cada tabla posee una **clave primaria** que identifica de forma única cada tupla.

### Hallazgos en el código Python actual y correcciones aplicadas

#### Caso A: Atributo compuesto `Aprendiz.datos_contacto`
En `main.py` (líneas 64–66), los datos de prueba inicializan aprendices concatenando correo y teléfono en una sola cadena:

```python
Aprendiz("Luis Felipe Pérez", "2001", 20, "luis.perez@correo.com | 3001112233")
```

Mantener una columna `datos_contacto VARCHAR` con múltiples datos separados por `|` vulnera la atomicidad de 1FN: dificulta validar correos únicos, buscar por teléfono o actualizar un solo dato sin reescribir la cadena completa.

- **Solución en 1FN:** descomponer el contacto en dos columnas atómicas dentro de `aprendiz`:
  - `correo_electronico VARCHAR(150) NOT NULL UNIQUE`
  - `telefono VARCHAR(30) NULL`

#### Caso B: Grupo repetitivo `Inscripcion.__calificaciones`
En `modelos/inscripcion.py`, cada objeto `Inscripcion` mantiene una lista embebida `self.__calificaciones: list[Calificacion]`. Si esto se llevara ingenuamente a una tabla (como `nota_1`, `nota_2`, `nota_3` o un texto separado por comas), se rompería la 1FN y además se incumpliría la regla del negocio que permite **3 o más calificaciones** por inscripción.

- **Solución en 1FN:** extraer el grupo repetitivo hacia la tabla independiente `calificacion`, donde cada fila representa exactamente una evaluación atómica vinculada a `inscripcion` mediante `id_inscripcion`.

### Verificación de 1FN por tabla

| Tabla | Clave primaria | Atomicidad de atributos | Sin grupos repetitivos | Cumple 1FN |
| :--- | :--- | :--- | :--- | :---: |
| `persona` | `id_persona` | `documento`, `nombre`, `edad` y marcas de tiempo son indivisibles. | Sí | Sí |
| `profesor` | `id_profesor` | `codigo`, `profesion` y `especialidad` son valores simples. | Sí | Sí |
| `aprendiz` | `id_aprendiz` | `correo_electronico` y `telefono` separados en columnas atómicas. | Sí | Sí |
| `modalidad` | `id_modalidad` | `codigo`, `nombre`, `descripcion`, `activa` son escalares. | Sí | Sí |
| `curso` | `id_curso` | Todos sus campos son escalares y las relaciones son FKs unitarias. | Sí | Sí |
| `inscripcion` | `id_inscripcion` | `fecha_inscripcion` y `estado` son atómicos; sin notas embebidas. | Sí | Sí |
| `calificacion` | `id_calificacion` | Una fila por evaluación (`descripcion`, `valor`, `fecha_registro`). | Sí | Sí |

---

## 3. Segunda Forma Normal (2FN)

### Regla
Una relación está en **2FN** si:
1. Está en **1FN**.
2. Todo atributo no primo (que no forma parte de ninguna clave candidata) presenta **dependencia funcional completa** respecto a toda clave candidata (es decir, no depende solo de una parte de una clave compuesta).

### Análisis de dependencias parciales en el dominio

Aunque todas las tablas emplean claves primarias subrogadas de una sola columna (`id_<tabla>`), la 2FN debe verificarse también respecto a cualquier **clave candidata compuesta** —especialmente en la tabla asociativa `inscripcion`, cuya clave candidata natural es `(id_aprendiz, id_curso)`.

#### Caso A: Tabla `inscripcion` y su clave candidata `(id_aprendiz, id_curso)`
Supóngase un diseño no normalizado donde `inscripcion` incluyera columnas como `nombre_aprendiz`, `correo_aprendiz`, `nombre_curso` o `duracion_horas`:

- `nombre_aprendiz` depende únicamente de `id_aprendiz` (dependencia parcial).
- `nombre_curso` y `duracion_horas` dependen únicamente de `id_curso` (dependencia parcial).
- Solo `fecha_inscripcion` y `estado` dependen del par completo `(id_aprendiz, id_curso)`.

- **Solución en 2FN:** `inscripcion` almacena exclusivamente los atributos propios de la matrícula (`id_aprendiz`, `id_curso`, `fecha_inscripcion`, `estado`, `creado_en`, `actualizado_en`). Los datos del aprendiz permanecen en `aprendiz`/`persona` y los del curso en `curso`.

#### Caso B: Tabla `calificacion` sin duplicación de claves de `aprendiz` ni `curso`
En el modelo Python actual (`modelos/calificacion.py`), cada instancia almacena `documento_aprendiz` y `codigo_curso`. Si una tabla SQL replicara `id_aprendiz`, `id_curso`, `nombre_curso` y `descripcion`/`valor`, se introducirían dependencias parciales y redundancias.

- **Solución en 2FN:** en `calificacion`, cada atributo no clave (`id_inscripcion`, `descripcion`, `valor`, `fecha_registro`, `actualizado_en`) depende funcionalmente de forma completa de `id_calificacion`.

### Verificación de 2FN

Todas las tablas (`persona`, `profesor`, `aprendiz`, `modalidad`, `curso`, `inscripcion`, `calificacion`) están en 1FN y ningún atributo no clave depende parcialmente de clave primaria ni de clave candidata compuesta. **Todas cumplen 2FN.**

---

## 4. Tercera Forma Normal (3FN)

### Regla
Una relación está en **3FN** si:
1. Está en **2FN**.
2. Ningún atributo no primo presenta **dependencia funcional transitiva** respecto a la clave primaria (es decir, ningún atributo no clave determina a otro atributo no clave: $PK \rightarrow A \rightarrow B$).

### Eliminación de dependencias transitivas en el proyecto

#### Caso 1: Extracción de `modalidad` desde `curso`
Si `curso` almacenara directamente `modalidad_nombre` y `modalidad_descripcion`:

$$
id\_curso \rightarrow modalidad\_nombre \rightarrow modalidad\_descripcion
$$

Existiría una dependencia transitiva: la descripción de la modalidad depende del tipo de modalidad, no del curso individual.

- **Solución en 3FN:** se extrae la tabla catálogo `modalidad(id_modalidad, codigo, nombre, descripcion, activa, creado_en)` y `curso` conserva únicamente la clave foránea `id_modalidad`.

#### Caso 2: Separación de `persona` respecto a `profesor` y `aprendiz`
En la versión actual en memoria, `Profesor` y `Aprendiz` se almacenan en dos diccionarios separados con sus propios campos `documento`, `nombre` y `edad`. Si un mismo ciudadano es simultáneamente profesor de un curso y aprendiz en otro, sus datos personales se duplican en ambas tablas, generando la dependencia transitiva:

$$
id\_profesor \rightarrow documento \rightarrow \{nombre, edad\}
$$
$$
id\_aprendiz \rightarrow documento \rightarrow \{nombre, edad\}
$$

- **Solución en 3FN:** se centralizan `documento`, `nombre` y `edad` en la tabla `persona`. Tanto `profesor` como `aprendiz` únicamente referencian `id_persona` (`UNIQUE`, `FK`), garantizando una única fuente de verdad para los datos personales.

#### Caso 3: Eliminación de `documento_aprendiz` y `codigo_curso` en `calificacion`
En el código Python actual, `Calificacion` guarda `documento_aprendiz` y `codigo_curso` pese a pertenecer a una `Inscripcion`. En SQL, si `calificacion` tuviera `id_inscripcion`, `id_aprendiz` e `id_curso`:

$$
id\_calificacion \rightarrow id\_inscripcion \rightarrow \{id\_aprendiz, id\_curso\}
$$

Habría una dependencia transitiva clara y riesgo de inconsistencia (por ejemplo, una nota apuntando a una inscripción de `CUR-01` pero con `id_curso` de `CUR-02`).

- **Solución en 3FN:** `calificacion` referencia exclusivamente `id_inscripcion`. El aprendiz y el curso se obtienen siempre por integridad referencial mediante `JOIN` a través de `inscripcion`.

#### Caso 4: Datos derivados no almacenados (`promedio`, `cantidad_calificaciones`, `estado_academico`)
Si `inscripcion` guardara columnas como `promedio` y `estado_academico` (`Pendiente`, `Aprobado`, `Reprobado`):

$$
calificacion.valor \rightarrow promedio \rightarrow estado\_academico
$$

Se introduciría redundancia derivada y dependencia transitiva interna (`promedio` determina `estado_academico` cuando hay $\ge 3$ notas). Cualquier modificación en `calificacion` podría dejar desactualizado el promedio en `inscripcion`.

- **Solución en 3FN:** el promedio, la cantidad de notas y el estado académico se calculan dinámicamente mediante consultas SQL (`COUNT`, `AVG`, `ROUND`) o en la capa de dominio (`EvaluadorAcademico`), nunca como columnas persistidas redundantes.

### Verificación de 3FN por tabla

| Tabla | Dependencias funcionales principales | Dependencias transitivas | Cumple 3FN |
| :--- | :--- | :--- | :---: |
| `persona` | `id_persona` (y `documento`) $\rightarrow$ `nombre`, `edad`, timestamps | Ninguna | Sí |
| `profesor` | `id_profesor` (y `id_persona`, `codigo`) $\rightarrow$ `profesion`, `especialidad`, timestamps | Ninguna | Sí |
| `aprendiz` | `id_aprendiz` (y `id_persona`, `correo_electronico`) $\rightarrow$ `telefono`, timestamps | Ninguna | Sí |
| `modalidad` | `id_modalidad` (y `codigo`, `nombre`) $\rightarrow$ `descripcion`, `activa`, `creado_en` | Ninguna | Sí |
| `curso` | `id_curso` (y `codigo`) $\rightarrow$ `nombre`, `descripcion`, `duracion_horas`, `id_modalidad`, `id_profesor`, timestamps | Ninguna | Sí |
| `inscripcion` | `id_inscripcion` (y `(id_aprendiz, id_curso)`) $\rightarrow$ `fecha_inscripcion`, `estado`, timestamps | Ninguna | Sí |
| `calificacion` | `id_calificacion` $\rightarrow$ `id_inscripcion`, `descripcion`, `valor`, timestamps | Ninguna | Sí |

---

## 5. Ejemplos concretos de anomalías evitadas

| Escenario | Sin normalización (diseño defectuoso) | Con el diseño normalizado en 3FN | Tipo de anomalía evitada |
| :--- | :--- | :--- | :--- |
| **Crear una nueva modalidad `"Formación Dual"`** | Si la modalidad solo fuera texto dentro de `curso`, no se podría registrar `"Formación Dual"` ni su descripción hasta crear al menos un curso que la utilice. | Se inserta directamente en la tabla `modalidad` de forma independiente a la existencia de cursos. | **Inserción** |
| **Actualizar la descripción de `"Formación Complementaria"`** | Si cada curso guardara `modalidad_descripcion`, habría que actualizar decenas o cientos de filas en `curso`; un fallo parcial dejaría cursos con descripciones distintas para la misma modalidad. | Se actualiza una única fila en `modalidad`; todos los cursos reflejan el cambio instantáneamente mediante `id_modalidad`. | **Actualización** |
| **Corregir el nombre o edad de una persona que es profesor y aprendiz** | Al guardar `nombre` y `edad` por separado en `profesor` y `aprendiz`, actualizar solo un perfil generaría dos versiones contradictorias de la misma persona. | Se actualiza una sola fila en `persona`; ambos perfiles consultan siempre la misma fuente de verdad. | **Actualización** |
| **Modificar la nota #3 de un aprendiz en `CUR-01`** | Si `inscripcion` almacenara `promedio` y `estado_academico`, cambiar una calificación exigiría sincronización manual; un olvido dejaría `Reprobado` a alguien cuyo nuevo promedio es `3.01`. | Solo se actualiza `calificacion.valor`; el promedio y el estado se calculan en tiempo real sobre las notas vigentes. | **Actualización** |
| **Eliminar el último curso de una modalidad** | Si los datos de modalidad vivieran dentro de `curso`, borrar el último curso de `"Formación Titulada"` destruiría la definición de la modalidad. | La fila de `modalidad` permanece intacta en su tabla catálogo aunque no tenga cursos asociados. | **Eliminación** |
| **Eliminar una calificación específica** | Si las notas estuvieran incrustadas en la misma fila de `inscripcion`, borrar la única nota podría obligar a eliminar o dejar en nulo la inscripción completa. | Se elimina únicamente la fila correspondiente en `calificacion` por `id_calificacion`, conservando intacta la `inscripcion`. | **Eliminación** |
