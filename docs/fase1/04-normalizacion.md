# 04. Normalización (1FN, 2FN y 3FN)

Al pasar el proyecto de memoria a PostgreSQL revisamos cada tabla contra las tres primeras formas normales para no repetir datos y evitar problemas al insertar, actualizar o borrar registros.

## Primera Forma Normal (1FN)

La 1FN exige que cada columna guarde un solo valor indivisible (sin varios datos pegados en el mismo campo), que no existan listas o columnas repetidas dentro de una misma fila y que todas las tablas tengan clave primaria.

Al mirar el código Python encontramos dos casos claros que tuvimos que corregir para cumplir 1FN:

1. **Datos de contacto pegados en `Aprendiz`:** en `main.py` se cargan aprendices así:
   `Aprendiz("Luis Felipe Pérez", "2001", 20, "luis.perez@correo.com | 3001112233")`.
   Si guardáramos esa cadena tal cual en una sola columna, mezclaríamos correo y teléfono en el mismo campo. Por eso los separamos en dos columnas simples dentro de `aprendiz`: `correo_electronico` y `telefono`.
2. **Lista de notas dentro de `Inscripcion`:** en Python cada inscripción tiene una lista `__calificaciones`. Llevar eso a columnas tipo `nota1`, `nota2`, `nota3` rompería la 1FN y además nos impediría registrar más de 3 notas (que sí permite el sistema). Por eso sacamos las notas a la tabla independiente `calificacion`, con una fila por cada nota.

Con esos dos ajustes y asignando una clave primaria (`id_<tabla>`) a cada una de las 7 tablas (`persona`, `profesor`, `aprendiz`, `modalidad`, `curso`, `inscripcion` y `calificacion`), todas las columnas quedan con valores simples y sin grupos repetitivos.

## Segunda Forma Normal (2FN)

La 2FN exige cumplir 1FN y asegurar que ningún campo dependa solo de una parte de una clave compuesta.

Aunque nuestras tablas usan un ID propio de una sola columna como clave primaria, igual revisamos la tabla intermedia `inscripcion`, porque su combinación natural única es `(id_aprendiz, id_curso)`. En ella guardamos únicamente `fecha_inscripcion` y `estado`, ya que ambos datos dependen del par completo (ese aprendiz inscrito en ese curso).

Si hubiéramos puesto `nombre_aprendiz` o `nombre_curso` dentro de `inscripcion`, el nombre del aprendiz dependería solo de `id_aprendiz` y el del curso solo de `id_curso`, incumpliendo la 2FN. Lo mismo habría pasado si `calificacion` guardara datos del curso o del aprendiz aparte de su vínculo con `inscripcion`. Al dejar cada dato en su tabla correspondiente, todas las tablas cumplen 2FN.

## Tercera Forma Normal (3FN)

La 3FN exige cumplir 2FN y que ningún atributo que no sea clave dependa de otro atributo que tampoco sea clave (dependencias transitivas). Aplicamos esto en cuatro decisiones concretas del diseño:

- **Separar `modalidad` de `curso`:** si `curso` tuviera `modalidad_nombre` y `modalidad_descripcion`, la descripción dependería del nombre de la modalidad y no del curso. Al mover esos datos a la tabla `modalidad`, `curso` solo guarda `id_modalidad`.
- **Separar `persona` de `profesor` y `aprendiz`:** hoy en memoria `Profesor` y `Aprendiz` guardan por separado `documento`, `nombre` y `edad`. Si una misma persona fuera profesor y aprendiz al tiempo, tendríamos sus datos repetidos en dos tablas dependiendo del mismo documento. Con la tabla `persona`, `nombre` y `edad` existen una sola vez y tanto `profesor` como `aprendiz` solo apuntan a `id_persona`.
- **Quitar `codigo_curso` y `documento_aprendiz` de `calificacion`:** en `modelos/calificacion.py` cada nota guarda esos dos campos aunque ya vive dentro de una inscripción. En base de datos eso sería redundante porque `id_inscripcion` ya determina quién es el aprendiz y cuál es el curso; dejarlos en `calificacion` abriría la puerta a inconsistencias.
- **No guardar `promedio` ni `estado_academico` en `inscripcion`:** el promedio sale de las notas en `calificacion` y el estado (`Pendiente`, `Aprobado`, `Reprobado`) depende de ese promedio y de la cantidad de notas. Guardarlos en `inscripcion` duplicaría información calculada y nos obligaría a recalcular columnas en cada cambio de nota.

## Ejemplos de anomalías que evita este diseño

| Situación | Problema sin normalizar | Cómo lo resuelve nuestro esquema | Anomalía evitada |
| :--- | :--- | :--- | :--- |
| Registrar una modalidad nueva como `"Formación Dual"` | Si la modalidad fuera solo texto dentro de `curso`, no podríamos crearla hasta tener al menos un curso que la use. | Se inserta directo en la tabla `modalidad`, sin necesidad de crear ningún curso todavía. | Inserción |
| Cambiar la descripción de `"Formación Complementaria"` | Habría que actualizar decenas de filas en `curso`; si alguna queda sin cambiar, habría descripciones contradictorias. | Se edita una sola fila en `modalidad` y todos los cursos ven el cambio por medio de `id_modalidad`. | Actualización |
| Corregir el nombre o la edad de alguien que es profesor y aprendiz | Tocaría actualizar dos tablas distintas y fácil quedarían dos versiones diferentes de la misma persona. | Se cambia una sola fila en `persona`; ambos roles leen siempre el mismo registro. | Actualización |
| Modificar una nota de `2.99` a `3.05` | Si `inscripcion` guardara `promedio` y `estado_academico`, un olvido al actualizar dejaría al aprendiz como `Reprobado` teniendo ya promedio `3.01`. | Solo se actualiza `calificacion.valor`; el promedio y el estado se calculan al momento de consultarlos. | Actualización |
| Borrar el último curso que tenía modalidad `"Formación Titulada"` | Si los datos de modalidad vivieran en `curso`, al borrar ese curso perderíamos el nombre y la descripción de la modalidad. | La fila en `modalidad` sigue existiendo intacta aunque no tenga cursos asociados. | Eliminación |
| Borrar una sola nota mal digitada | Si las notas vivieran dentro de la misma fila de la inscripción, borrar una nota afectaría el registro completo de la matrícula. | Se borra únicamente la fila de `calificacion` por su `id_calificacion`, sin tocar la inscripción. | Eliminación |
