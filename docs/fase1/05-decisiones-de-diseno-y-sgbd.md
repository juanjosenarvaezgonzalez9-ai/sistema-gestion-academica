# 05. Selección del SGBD y Decisiones Clave de Diseño

## 1. Selección del Sistema Gestor de Base de Datos: PostgreSQL

Para soportar la transición del Sistema de Gestión Académica desde persistencia en memoria hacia almacenamiento permanente y una futura **API REST en Python (sin frameworks automáticos)**, se selecciona **PostgreSQL** como gestor de base de datos relacional (SGBD).

### 1.1. Justificación técnica

| Criterio | Aporte de PostgreSQL al proyecto |
| :--- | :--- |
| **Cumplimiento estricto del estándar SQL** | PostgreSQL implementa rigurosamente ANSI/ISO SQL (CTEs, funciones de ventana, tipos precisos, restricciones declarativas), permitiendo escribir SQL limpio, portable y mantenible directamente desde repositorios manuales sin depender de un ORM. |
| **Integridad referencial y restricciones `CHECK`** | Aplica de forma estricta `FOREIGN KEY`, `UNIQUE`, `NOT NULL` y `CHECK` complejos (por ejemplo, `edad BETWEEN 1 AND 120`, `valor >= 0.00 AND valor <= 5.00`, `btrim(nombre) <> ''`, estados permitidos en `inscripcion`), protegiendo las reglas de negocio incluso ante accesos concurrentes o externos a la aplicación. |
| **Índices únicos funcionales y precisión numérica** | Permite crear índices como `CREATE UNIQUE INDEX ... ON curso (LOWER(codigo))` para replicar exactamente la lógica `.casefold()` del código Python actual, y ofrece el tipo `NUMERIC(3,2)` con aritmética decimal exacta para calificaciones y promedios. |
| **Concurrencia real para futura API REST (MVCC)** | Su arquitectura *Multi-Version Concurrency Control* (MVCC) garantiza transacciones ACID completas sin bloquear lecturas por escrituras, algo esencial cuando múltiples profesores y administradores consulten informes y registren calificaciones simultáneamente vía HTTP. |
| **Integración madura con Python puro** | Los controladores oficiales `psycopg` (v3) y `psycopg2` se integran limpiamente con Python estándar, consultas parametrizadas (prevención nativa de inyección SQL), *connection pooling* y el patrón `IRepositorio` ya existente en el proyecto (preservando DIP). |
| **Código abierto y despliegue uniforme con Docker** | Es software libre con licencia permisiva (sin costos de licenciamiento), ampliamente utilizado en producción y sumamente sencillo de replicar en cualquier entorno de desarrollo mediante una imagen oficial de Docker (ej. `postgres:16-alpine`), evitando diferencias de configuración entre integrantes del equipo. |

### 1.2. Breve comparativa frente a alternativas evaluadas

- **SQLite:** excelente para prototipos locales monousuario, pero presenta limitaciones de concurrencia de escritura bajo múltiples peticiones HTTP simultáneas, tipado dinámico débil por defecto y carencia de servidor cliente/servidor independiente para arquitectura de API REST.
- **MySQL / MariaDB:** opción sólida, pero históricamente menos estricta que PostgreSQL en validaciones SQL por defecto, manejo transaccional de DDL y expresiones avanzadas de índices/restricciones. PostgreSQL ofrece mayor rigor técnico y mejor alineación con arquitectura backend moderna en Python.

---

## 2. Decisiones clave de diseño de la base de datos

### Decisión 1: Herencia `Persona` -> `Profesor` / `Aprendiz` mediante relación `1:1` (*Class Table Inheritance*)

**Contexto:** En Python existe una jerarquía de herencia real: `Persona(ABC)` es la clase base de `Profesor` y `Aprendiz`. En el esquema relacional existen tres patrones clásicos para mapear herencia:

| Estrategia | Descripción | Evaluación para este proyecto |
| :--- | :--- | :--- |
| **Single Table Inheritance** (una tabla `persona` con columnas de ambos roles) | Todas las columnas (`codigo`, `profesion`, `especialidad`, `correo_electronico`, `telefono`) en una sola tabla con una columna `tipo`. | **Descartada:** obliga a permitir `NULL` en casi todos los campos específicos del rol, dificulta restricciones `NOT NULL` reales en BD y complica el caso en que una misma persona cumpla ambos roles. |
| **Concrete Table Inheritance** (solo `profesor` y `aprendiz`, sin `persona`) | Repite `documento`, `nombre` y `edad` en cada tabla. | **Descartada:** replica exactamente la brecha del sistema en memoria actual —duplica datos personales, rompe 3FN y permite documentos duplicados con información contradictoria entre profesor y aprendiz. |
| **Class Table Inheritance / Table-per-Type (ELEGIDA)** | Tabla supertipo `persona` + tablas especializadas `profesor` y `aprendiz` vinculadas mediante `id_persona` (`FK`, `UNIQUE`, `NOT NULL`). | **Seleccionada:** preserva 3FN, impide duplicar `documento`/`nombre`/`edad`, permite `NOT NULL` estrictos en cada rol, soporta que una persona tenga ambos roles sin redundancia y refleja directamente la jerarquía POO del dominio. |

**Nota sobre claves primarias en `profesor` y `aprendiz`:** Se eligió una PK subrogada propia (`id_profesor`, `id_aprendiz`) combinada con `id_persona UNIQUE NOT NULL FK` en lugar de usar `id_persona` como PK compartida. Esto garantiza un patrón uniforme en todas las tablas, desacopla los identificadores de recurso en la futura API REST (`/profesores/{id_profesor}` y `/aprendices/{id_aprendiz}`) y mantiene estrictamente la cardinalidad `1 : 0..1` gracias a la restricción `UNIQUE (id_persona)`.

---

### Decisión 2: Manejo de estados en `inscripcion` mediante `VARCHAR(20)` + `CHECK`

**Contexto:** En `modelos/inscripcion.py`, el atributo `estado` admite exactamente tres valores: `("Activa", "Finalizada", "Cancelada")`.

**Alternativas consideradas:**
1. Tipo `ENUM` nativo de PostgreSQL (`CREATE TYPE estado_inscripcion AS ENUM (...)`).
2. Tabla catálogo `estado_inscripcion`.
3. Columna `VARCHAR(20) NOT NULL DEFAULT 'Activa'` con restricción `CHECK (estado IN ('Activa', 'Finalizada', 'Cancelada'))`.

**Decisión:** Se adopta la **opción 3 (`VARCHAR(20)` + `CHECK`)**.

**Justificación:**
- Los estados administrativos de una inscripción son un conjunto pequeño, estable y conocido de dominio.
- Evita la rigidez operacional de los `ENUM` de PostgreSQL (que no permiten eliminar o renombrar valores fácilmente en migraciones sin recrear tipos) y evita un `JOIN` adicional innecesario en cada consulta de matrícula.
- Si en el futuro se agrega un estado adicional (ej. `'Suspendida'`), basta actualizar la restricción `CHECK` mediante un `ALTER TABLE` sencillo y atómico.

---

### Decisión 3: Rendimiento académico y promedios calculados dinámicamente (no almacenados)

**Contexto:** El sistema calcula para cada inscripción:
- Cantidad de calificaciones registradas (`COUNT`).
- Promedio redondeado a 2 decimales (`ROUND(AVG(valor), 2)`).
- Cumplimiento del mínimo de 3 notas (`COUNT >= 3`).
- Estado académico (`'Pendiente'` si `< 3`, `'Aprobado'` si promedio `>= 3.00`, `'Reprobado'` si `< 3.00`).

**Decisión:** **No se almacenan** las columnas `promedio`, `cantidad_calificaciones` ni `estado_academico` en la tabla `inscripcion`.

**Justificación:**
- Son datos derivados que violarían el principio de fuente única de verdad y abrirían la puerta a anomalías de actualización cada vez que un profesor registre, modifique o elimine una nota.
- El cálculo dinámico mantiene alineada la arquitectura con `EvaluadorAcademico` (`IEvaluador`), respetando SRP y OCP (si mañana cambia la nota mínima de aprobación de `3.0` a `3.5` o el mínimo de notas de `3` a `4`, no hay datos históricos corruptos que recalcular en disco).
- En PostgreSQL, este cálculo es extremadamente rápido sobre el índice `idx_calificacion_id_inscripcion` y puede exponerse fácilmente como consulta o vista SQL (`VIEW`), por ejemplo:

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

---

### Decisión 4: Claves primarias subrogadas (`SERIAL`) + restricciones `UNIQUE` sobre claves naturales

**Contexto:** En la versión en memoria, las entidades se indexan por cadenas de negocio (`documento`, `codigo`, `"doc::codigo"`).

**Decisión:** Todas las tablas utilizan claves primarias subrogadas enteras (`SERIAL`), conservando restricciones `UNIQUE` sobre las claves naturales (`persona.documento`, `profesor.codigo`, `curso.codigo`, `modalidad.codigo`, `aprendiz.correo_electronico` y el par `(id_aprendiz, id_curso)` en `inscripcion`).

**Justificación:**
- Las claves naturales pueden corregirse por errores de digitación (ej. corrección de un documento o recodificación de un curso) sin tener que propagar actualizaciones masivas en tablas relacionadas.
- Las claves foráneas enteras (`INTEGER`, 4 bytes) son más compactas y rápidas de indexar y unir (`JOIN`) que cadenas `VARCHAR` compuestas.
- En la futura API REST, los identificadores numéricos limpios evitan problemas de codificación URL con caracteres especiales (como `::`, espacios o tildes) y dotan a `calificacion` de una identidad estable (`id_calificacion`), eliminando la fragilidad del índice posicional actual.

---

### Decisión 5: Catálogo `modalidad` en base de datos para sostener OCP

**Contexto:** En Python, `ModalidadCurso` aplica el principio Abierto/Cerrado (OCP), permitiendo agregar `ModalidadDualPrueba` sin modificar `Curso`.

**Decisión:** Modelar `modalidad` como tabla catálogo con `codigo`, `nombre`, `descripcion` y `activa`, en lugar de codificar modalidades como un `CHECK` fijo dentro de `curso`.

**Justificación:** Agregar nuevas modalidades (Formación Dual, Virtual, Seminario, etc.) se realiza mediante un `INSERT` de datos, sin alterar la estructura de la tabla `curso` ni desplegar migraciones destructivas. Además, la bandera `activa` permite retirar modalidades obsoletas sin romper el historial de cursos ya dictados.

---

### Decisión 6: Precisión exacta con `NUMERIC(3,2)` y paridad `.casefold()`

- **`NUMERIC(3,2)` en `calificacion.valor`:** evita errores de precisión inherentes al estándar binario IEEE 754 (`float`) cuando se evalúan umbrales exactos como `2.99` frente a `3.00`, garantizando exactitud decimal en promedios y auditorías.
- **Índices únicos funcionales `LOWER(codigo)`:** en `GestionAcademica`, los códigos `CUR-01` y `cur-01` (o `PROF-01` y `prof-01`) se consideran duplicados mediante `.casefold()`. Crear `UNIQUE INDEX` sobre `LOWER(codigo)` traslada esa garantía directamente a PostgreSQL, protegiendo la unicidad incluso bajo inserciones concurrentes.

---

### Decisión 7: Integridad referencial diferenciada y conservación temporal de `edad`

- **Políticas `ON DELETE` alineadas con la sensibilidad del dato:**
  - `RESTRICT` en `persona`, `modalidad`, `aprendiz` y `curso` (hacia `inscripcion`) para evitar borrados en cascada accidentales que destruyan historial académico.
  - `SET NULL` únicamente en `curso.id_profesor`, reflejando que un curso puede quedar temporalmente `"Sin asignar"`.
  - `CASCADE` únicamente en `calificacion.id_inscripcion`, reflejando que las calificaciones son parte indivisible de una inscripción específica.
- **Compatibilidad de `persona.edad`:** el aplicativo actual solicita `edad` (entero `1..120`) y no fecha de nacimiento. Para mantener compatibilidad total durante la migración de persistencia (Fase 2), se conserva `edad SMALLINT CHECK (edad BETWEEN 1 AND 120)`. Como mejora evolutiva posterior se recomienda incorporar `fecha_nacimiento DATE` (calculando la edad dinámicamente) para evitar el envejecimiento estático del dato con el paso de los años.
- **Evolución hacia autenticación en la API REST:** la arquitectura actual valida el Portal del Profesor únicamente con el documento. Cuando se construya la API REST, el esquema podrá extenderse de forma no invasiva añadiendo una tabla `cuenta_usuario` vinculada `1:1` a `persona` (con hash de contraseña y estado de cuenta), manteniendo intactas las 7 tablas del dominio académico diseñadas en esta fase.
