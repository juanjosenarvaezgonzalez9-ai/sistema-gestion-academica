# 05. Elección del SGBD y decisiones de diseño

## Por qué elegimos PostgreSQL

Para reemplazar el almacenamiento en memoria y preparar la futura API REST en Python (sin frameworks automáticos) optamos por **PostgreSQL**. Estas son las razones principales por las que nos parece la mejor opción para el proyecto:

- **Cumple bien el estándar SQL:** como vamos a escribir las consultas a mano dentro de nuestros repositorios (sin ORM), nos sirve un motor que maneje SQL estándar de forma clara y predecible, tanto para consultas simples como para `JOIN` y agregaciones de informes.
- **Protege las reglas del negocio desde la base de datos:** PostgreSQL aplica de manera estricta las claves foráneas, las restricciones `UNIQUE`, `NOT NULL` y `CHECK`. Así, reglas como la edad válida (`1` a `120`), el rango de notas (`0.00` a `5.00`) o los estados permitidos en una inscripción quedan protegidas incluso si algo falla en el código.
- **Maneja bien la concurrencia para la API REST:** cuando pasemos de consola a una API HTTP habrá varios profesores o administradores consultando reportes y subiendo notas al mismo tiempo. PostgreSQL trabaja con transacciones ACID y control de concurrencia (MVCC), de modo que las lecturas no bloquean las escrituras.
- **Se integra directo con Python puro:** con `psycopg` o `psycopg2` podemos conectarnos sin frameworks pesados, usar consultas parametrizadas para evitar inyección SQL y enchufar los nuevos repositorios en `GestionAcademica` aprovechando las interfaces que ya tiene el proyecto.
- **Es código abierto y fácil de correr en equipo con Docker:** no requiere licencias y podemos levantar exactamente la misma versión de PostgreSQL en el computador de cada integrante usando un contenedor Docker (por ejemplo con la imagen oficial `postgres:16-alpine`), evitando problemas de instalación local.

También consideramos **SQLite** y **MySQL**. Descartamos SQLite porque está pensado para uso local de un solo archivo y se queda corto cuando varios usuarios escriben a la vez en una API REST. Frente a MySQL, preferimos PostgreSQL por ser más estricto con los tipos de datos, las restricciones `CHECK` y el manejo de SQL estándar.

## Decisiones clave de diseño

### 1. Herencia de `Persona` a `Profesor` y `Aprendiz` con relación 1:1

En Python `Profesor` y `Aprendiz` heredan de `Persona`. Para llevar esto a tablas evaluamos tres opciones: meter todo en una sola tabla `persona` con muchos campos en nulo, crear solo `profesor` y `aprendiz` repitiendo los datos personales, o crear `persona` como tabla base conectada 1 a 1 con `profesor` y `aprendiz`.

Nos quedamos con la tercera opción (`persona` + relación `1:1` con `profesor` y `aprendiz` usando `id_persona UNIQUE NOT NULL`). Así evitamos llenar tablas de `NULL`, no repetimos `documento`, `nombre` ni `edad`, y además resolvemos un hueco del sistema actual: ahora una persona puede existir una sola vez en `persona` e incluso tener ambos perfiles si alguna vez un profesor toma un curso como aprendiz.

### 2. Estados de `inscripcion` con `VARCHAR(20)` y `CHECK`

En `modelos/inscripcion.py` los estados válidos son solo tres: `'Activa'`, `'Finalizada'` y `'Cancelada'`. En lugar de crear una tabla catálogo extra o un tipo `ENUM` de PostgreSQL (que suele ser incómodo de modificar en migraciones futuras), optamos por una columna `VARCHAR(20)` con `DEFAULT 'Activa'` y una restricción `CHECK`. Es sencillo de leer, evita un `JOIN` innecesario y se puede ampliar fácilmente con un `ALTER TABLE` si algún día aparece otro estado.

### 3. Promedios y rendimiento académico calculados, no guardados

Aunque los usuarios consultan todo el tiempo el promedio, si cumple el mínimo de 3 notas y si el aprendiz quedó `Pendiente`, `Aprobado` o `Reprobado`, decidimos **no guardar** esos campos en la tabla `inscripcion`.

La razón es práctica: si se agrega, edita o borra una calificación, tener promedios guardados obliga a mantenerlos sincronizados a mano y cualquier descuido deja datos desactualizados. Calculándolos sobre la marcha con SQL o desde `EvaluadorAcademico` siempre obtenemos el resultado real y, si más adelante cambia la nota mínima de aprobación de `3.0` a otro valor, no hay que rehacer registros históricos.

Por ejemplo, en PostgreSQL el rendimiento por inscripción se obtiene directo con esta consulta:

```sql
SELECT
    i.id_inscripcion,
    p.documento AS documento_aprendiz,
    p.nombre    AS nombre_aprendiz,
    c.codigo    AS codigo_curso,
    COUNT(cal.id_calificacion) AS cantidad_calificaciones,
    COALESCE(ROUND(AVG(cal.valor), 2), 0.00) AS promedio,
    (COUNT(cal.id_calificacion) >= 3) AS cumple_minimo,
    CASE
        WHEN COUNT(cal.id_calificacion) < 3 THEN 'Pendiente'
        WHEN ROUND(AVG(cal.valor), 2) >= 3.00 THEN 'Aprobado'
        ELSE 'Reprobado'
    END AS estado_academico
FROM inscripcion i
JOIN aprendiz a ON a.id_aprendiz = i.id_aprendiz
JOIN persona p  ON p.id_persona = a.id_persona
JOIN curso c    ON c.id_curso = i.id_curso
LEFT JOIN calificacion cal ON cal.id_inscripcion = i.id_inscripcion
GROUP BY i.id_inscripcion, p.documento, p.nombre, c.codigo;
```

### 4. IDs propios (`SERIAL`) junto a claves naturales `UNIQUE`

En memoria el sistema usa `documento`, `codigo` y `"doc::codigo"` como claves. En PostgreSQL preferimos usar IDs numéricos autoincrementales (`id_persona`, `id_profesor`, `id_aprendiz`, `id_curso`, `id_inscripcion`, `id_calificacion`) y mantener las restricciones `UNIQUE` sobre `documento`, `codigo`, `correo_electronico` y `(id_aprendiz, id_curso)`.

Esto nos da tres ventajas: si hay que corregir un documento o código mal escrito no hace falta actualizar claves foráneas en cascada, las uniones por enteros son más livianas y en la futura API REST las rutas quedan limpias (por ejemplo `/inscripciones/5/calificaciones/12` en vez de usar índices de lista o textos con `::`).

### 5. `NUMERIC(3,2)` para calificaciones y tabla catálogo `modalidad`

Para `calificacion.valor` elegimos `NUMERIC(3,2)` en vez de `FLOAT` o `DOUBLE PRECISION`, porque el tipo numérico decimal evita pequeños errores de redondeo al comparar notas exactas como `2.99` frente a `3.00`.

Por su parte, llevar `modalidad` a una tabla catálogo mantiene en base de datos el mismo principio Abierto/Cerrado (OCP) que ya tiene el proyecto en Python: si mañana necesitamos `"Formación Dual"` o `"Formación Virtual"`, solo insertamos una fila en `modalidad` sin modificar la tabla `curso`. Además, la columna `activa` permite deshabilitar una modalidad vieja sin borrar los cursos que ya la usaban.

### 6. Compatibilidad con `edad` y proyección hacia la API REST

El programa actual pide la `edad` como entero (`1` a `120`) y no la fecha de nacimiento. Decidimos conservar `edad` en `persona` para no romper la compatibilidad con el aplicativo actual durante la migración a PostgreSQL, aunque dejamos claro que en una versión posterior conviene reemplazarla por `fecha_nacimiento` para que no se desactualice cada año.

De forma parecida, el Portal del Profesor hoy solo valida el documento sin contraseña. Cuando implementemos la API REST podremos agregar una tabla de cuentas/credenciales conectada 1 a 1 con `persona` sin tener que rediseñar ninguna de estas 7 tablas.
