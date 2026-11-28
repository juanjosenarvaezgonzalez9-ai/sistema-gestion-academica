# 01. Análisis del sistema actual

Antes de diseñar la base de datos en PostgreSQL revisamos todos los archivos del proyecto actual en Python para entender exactamente cómo funciona hoy, qué datos guarda cada clase y qué nos hace falta para pasar a una base de datos real y luego a una API REST.

## Cómo está organizado el proyecto hoy

La aplicación funciona en consola con Python puro (sin frameworks ni librerías externas) y está repartida en cinco partes:

- `modelos/`: clases del dominio con sus atributos y validaciones (`persona.py`, `profesor.py`, `aprendiz.py`, `modalidad.py`, `curso.py`, `inscripcion.py`, `calificacion.py`).
- `interfaces/`: clases abstractas que definen los contratos para repositorios (`repositorios.py`), cálculo de notas (`evaluacion.py`) e informes (`reportes.py`).
- `infraestructura/`: tiene únicamente `repositorio_memoria.py`, que guarda todo en diccionarios dentro de la memoria RAM.
- `servicios/`: concentra la lógica principal en `gestion_academica.py`, el cálculo de promedios en `evaluador_academico.py` y el texto de los reportes en `generador_informes.py`.
- `main.py` y `tests/test_sistema_academico.py`: el menú interactivo en consola, la carga de datos de prueba y las 6 pruebas unitarias con `unittest`.

## Clases existentes, atributos y responsabilidades

### Modelos (`modelos/`)

**`Persona` (`modelos/persona.py`)** es la clase base abstracta de la que heredan `Profesor` y `Aprendiz`. Guarda tres atributos privados: `__nombre` (`str`), `__documento` (`str`) y `__edad` (`int`). Sus setters verifican que nombre y documento no estén vacíos y que la edad sea un entero entre 1 y 120 (rechazando valores booleanos). Además exige que las subclases implementen `obtener_rol()` y `mostrar_informacion()`.

**`Profesor` (`modelos/profesor.py`)** hereda de `Persona` y agrega `__profesion`, `__codigo` y `__especialidad`, todos `str` no vacíos. Su `obtener_rol()` devuelve `"Profesor"` y `mostrar_informacion()` arma la línea con sus datos personales y de docente.

**`Aprendiz` (`modelos/aprendiz.py`)** también hereda de `Persona` y solo suma un atributo propio: `__datos_contacto` (`str` no vacío). Al revisar `main.py` notamos un detalle importante: en los datos de prueba este campo guarda correo y teléfono pegados en un solo texto (por ejemplo, `"luis.perez@correo.com | 3001112233"`), mientras que en las pruebas unitarias solo recibe un correo (`"luis@correo.com"`). Esto lo tuvimos muy en cuenta al normalizar la base de datos.

**`ModalidadCurso`, `FormacionTitulada` y `FormacionComplementaria` (`modelos/modalidad.py`)** definen el tipo de formación de un curso. `ModalidadCurso` es una clase abstracta con `obtener_tipo()`, `obtener_descripcion()` y `__str__()`. Las dos clases concretas devuelven `"Formación Titulada"` y `"Formación Complementaria"` con sus respectivas descripciones. En los tests incluso existe `ModalidadDualPrueba` para comprobar que se pueden crear modalidades nuevas sin tocar `Curso`.

**`Curso` (`modelos/curso.py`)** representa cada curso ofertado. Tiene `__codigo` (`str`), `__nombre` (`str`), `__descripcion` (`str`), `__duracion_horas` (`int` mayor a 0), `__modalidad` (obligatoriamente una instancia de `ModalidadCurso`) y `__profesor` (`Optional[Profesor]`, que arranca en `None` si todavía no se asigna docente). Incluye el método `asignar_profesor()` y `mostrar_informacion()`.

**`Inscripcion` (`modelos/inscripcion.py`)** une a un `Aprendiz` con un `Curso`. Define la constante `ESTADOS_VALIDOS = ("Activa", "Finalizada", "Cancelada")` y guarda `__aprendiz`, `__curso`, `__fecha_inscripcion` (texto en formato ISO `YYYY-MM-DD`, por defecto la fecha de hoy), `__estado` (por defecto `"Activa"`) y una lista interna `__calificaciones: list[Calificacion]`.

Para identificar cada inscripción en memoria usa el método estático `generar_clave()`, que arma un texto como `"2001::CUR-01"`. También tiene `agregar_calificacion()` (donde revisa a mano que el documento del aprendiz y el código del curso coincidan con la inscripción) y `modificar_calificacion()`, que edita una nota usando su posición (`indice`) dentro de la lista. La propiedad `calificaciones` devuelve una copia de la lista para que nadie la altere desde afuera.

**`Calificacion` (`modelos/calificacion.py`)** modela una nota individual. Tiene las constantes `NOTA_MINIMA = 0.0` y `NOTA_MAXIMA = 5.0`, y los atributos privados `__codigo_curso`, `__documento_aprendiz`, `__descripcion` (como `"Parcial 1"` o `"Taller 1"`) y `__valor` (`float` entre `0.0` y `5.0`). Aquí detectamos otra cosa clave: cada calificación repite `codigo_curso` y `documento_aprendiz` a pesar de estar guardada dentro de una `Inscripcion`.

### Interfaces, infraestructura y servicios

| Archivo | Clases | Qué hacen |
| :--- | :--- | :--- |
| `interfaces/repositorios.py` | `IRepositorioLectura`, `IRepositorioEscritura`, `IRepositorio` | Separan las operaciones de consulta (`obtener_por_id`, `listar_todos`, `existe`) de las de escritura (`guardar`, `actualizar`, `eliminar`) usando tipos genéricos (`Generic[T]`). |
| `interfaces/evaluacion.py` | `ResultadoEvaluacion`, `IEvaluador` | `ResultadoEvaluacion` es una `dataclass` congelada con `cantidad_calificaciones`, `promedio`, `cumple_minimo` y `estado`. `IEvaluador` define los métodos para calcular promedios y estados. |
| `interfaces/reportes.py` | `IGeneradorInforme` | Contrato para generar los informes de curso, aprendiz y profesor. |
| `infraestructura/repositorio_memoria.py` | `RepositorioMemoria` | Implementa `IRepositorio` guardando los objetos en `__datos: dict[str, T]`. Valida que la clave no venga vacía y lanza error si se repite al guardar o si no existe al actualizar/eliminar. |
| `servicios/evaluador_academico.py` | `EvaluadorAcademico` | Implementa `IEvaluador`. Aplica las reglas de negocio: mínimo 3 notas y mínimo `3.0` para aprobar. Redondea el promedio a 2 decimales y devuelve `"Pendiente"`, `"Aprobado"` o `"Reprobado"`. |
| `servicios/generador_informes.py` | `GeneradorInformesConsola` | Implementa `IGeneradorInforme` y construye los reportes en texto plano para imprimir en terminal, usando `IEvaluador` para contar aprobados, reprobados, pendientes y promedios. |
| `servicios/gestion_academica.py` | `GestionAcademica` | Es el servicio central que recibe los 4 repositorios, el evaluador y el generador de informes por constructor. Coordina todos los registros, búsquedas, validaciones de duplicados, consultas cruzadas, reportes y permisos del Portal del Profesor. |

## Cómo se aplican POO y SOLID en el código

El proyecto ya tiene una buena base orientada a objetos que queremos mantener cuando migremos a PostgreSQL:

- **Encapsulamiento y abstracción:** los atributos sensibles son privados con doble guion bajo y se validan en sus `@property` y setters. Además, `Persona`, `ModalidadCurso` y las interfaces de `interfaces/` definen solo lo necesario usando `ABC`.
- **Herencia y polimorfismo:** `Profesor` y `Aprendiz` heredan de `Persona` y sobrescriben `obtener_rol()` y `mostrar_informacion()`. Por eso `GestionAcademica.listar_personas_sistema()` puede juntar ambos en una sola lista de `Persona` y `main.py` los imprime sin preguntar de qué tipo es cada objeto. Lo mismo pasa con `Curso` y cualquier subclase de `ModalidadCurso`.
- **SRP (Responsabilidad Única):** los modelos validan datos, `RepositorioMemoria` guarda en RAM, `EvaluadorAcademico` calcula rendimiento, `GeneradorInformesConsola` formatea texto y `main.py` solo habla con el usuario. Eso sí, `GestionAcademica` ya tiene 23 métodos públicos repartidos en varios módulos, así que cuando pasemos a la API REST seguramente nos convenga dividirla un poco.
- **OCP y LSP:** agregar una nueva modalidad no obliga a modificar `Curso`, y cualquier profesor o aprendiz funciona en lugar de `Persona` sin romper nada.
- **ISP y DIP:** las interfaces están separadas en contratos pequeños (`IRepositorioLectura`, `IRepositorioEscritura`, `IEvaluador`, `IGeneradorInforme`) y `GestionAcademica` los recibe inyectados desde `crear_gestion_academica()` en `main.py`. Esto es una ventaja enorme: para pasar a PostgreSQL vamos a poder crear repositorios nuevos sin reescribir las reglas del negocio.

## Relaciones entre objetos y almacenamiento temporal

En memoria los objetos se conectan mediante referencias directas:

```text
Persona (abstracta)
 ├── Profesor  <--- (opcional) ---  Curso  ---> ModalidadCurso
 └── Aprendiz                         ^
        ^                             |
        └─────── Inscripcion ─────────┘
                      |
                      └── lista __calificaciones (0, 1 o más Calificacion)
```

Al arrancar el programa, `crear_gestion_academica()` crea cuatro instancias de `RepositorioMemoria`:

1. `repo_profesores`, indexado por `profesor.documento`. Como también debe evitar códigos de profesor repetidos sin importar mayúsculas, `GestionAcademica` recorre toda la lista comparando con `.casefold()`.
2. `repo_aprendices`, indexado por `aprendiz.documento`.
3. `repo_cursos`, indexado por `curso.codigo` (también recorre todos los cursos con `.casefold()` para bloquear duplicados como `CUR-01` y `cur-01`).
4. `repo_inscripciones`, indexado por la clave compuesta `"documento::codigo"`.

Ni las modalidades ni las calificaciones tienen repositorio propio: las modalidades son clases instanciadas al vuelo y las calificaciones viven dentro de cada objeto `Inscripcion`. Cuando se cierra `main.py`, todo lo que estaba en esos diccionarios se pierde.

## Operaciones que hacen los usuarios hoy

En el menú de `main.py` el usuario cuenta con estos flujos:

- **Profesores:** registrar (validando documento y código únicos), listar todos y buscar por documento.
- **Aprendices:** registrar (validando documento único), listar todos y buscar por documento. También hay una opción general en el menú principal para listar todas las personas del sistema juntas.
- **Cursos:** registrar curso eligiendo modalidad, asignar un profesor existente a un curso, listar cursos, buscar por código y consultar los cursos que tiene asignados un profesor.
- **Inscripciones:** inscribir un aprendiz en un curso (bloqueando inscripciones repetidas), consultar los cursos en los que está un aprendiz y ver los aprendices inscritos en un curso.
- **Calificaciones y rendimiento:** registrar una o varias notas entre `0.0` y `5.0`, modificar una nota eligiendo su número en la lista, consultar promedio y estado (`Pendiente` con menos de 3 notas, `Aprobado` desde `3.0` o `Reprobado` por debajo de `3.0`) y generar informes en consola por curso o por aprendiz.
- **Portal del Profesor:** el docente ingresa con su documento y solo puede ver sus cursos asignados, listar los aprendices de esos cursos, registrar o editar notas en ellos, consultar promedios y sacar su propio informe. Si intenta tocar un curso de otro docente, el servicio lanza `PermissionError`.
- **Datos de prueba:** la opción 8 carga 2 profesores (`1001`, `1002`), 3 aprendices (`2001`, `2002`, `2003`), 3 cursos (`CUR-01` a `CUR-03`), 5 inscripciones y sus calificaciones de ejemplo.

## Limitaciones que encontramos para pasar a PostgreSQL y API REST

Revisando el código detectamos varios puntos que el diseño de la base de datos tiene que resolver:

1. **Los datos se borran al cerrar el programa:** todo vive en diccionarios en RAM, sin persistencia ni respaldo.
2. **Un mismo documento se puede repetir entre profesores y aprendices:** `repo_profesores` y `repo_aprendices` no se cruzan entre sí. Hoy nada impide registrar el documento `"1001"` como profesor y luego otra vez como aprendiz con un nombre o una edad diferente.
3. **`datos_contacto` mezcla varios datos en un solo texto:** guardar `"correo | teléfono"` en una cadena impide buscar o validar cada dato por separado.
4. **Datos repetidos en `Calificacion`:** guardar `codigo_curso` y `documento_aprendiz` dentro de cada calificación sobra si ya pertenece a una inscripción, y obliga a validaciones manuales en Python.
5. **Editar notas por índice de lista es frágil:** en una API REST con varios usuarios a la vez, actualizar la "nota en posición 2" puede fallar si alguien agrega o borra otra nota antes. Cada calificación necesita su propio ID en base de datos.
6. **Búsquedas lentas recorriendo todo en memoria:** métodos como `obtener_cursos_de_profesor`, `obtener_cursos_de_aprendiz` y `obtener_aprendices_de_curso` llaman a `listar_todos()` y filtran con ciclos en Python. Con SQL eso se resuelve directo con `JOIN`, `WHERE` e índices.
7. **Notas en `float` binario:** usar `float` puede provocar detalles de redondeo en los límites (como `2.99` vs `3.00`); en PostgreSQL es mucho más seguro usar `NUMERIC(3,2)`.
8. **Faltan operaciones de edición, borrado y ciclo de vida:** aunque el modelo `Inscripcion` acepta `"Finalizada"` y `"Cancelada"`, todavía no hay métodos para cambiar ese estado ni para editar o eliminar profesores, aprendices, cursos o calificaciones.
9. **Sin concurrencia ni autenticación real:** hoy el sistema es para un solo usuario en consola y el Portal del Profesor solo pide el documento sin contraseña ni tokens. Además, `GeneradorInformesConsola` devuelve texto para terminal, por lo que en la futura API REST habrá que crear otra implementación que devuelva datos estructurados en JSON.
10. **Guardar `edad` en vez de fecha de nacimiento:** el aplicativo pide la edad directamente como entero (`1` a `120`). En base de datos la edad queda fija y se desactualiza cada año; por ahora la conservamos para no romper la compatibilidad con el programa actual, pero dejamos anotado que a futuro conviene cambiarla por fecha de nacimiento.
