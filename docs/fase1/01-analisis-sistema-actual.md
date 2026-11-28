# 01. Análisis del Sistema Actual

## 1. Propósito del análisis

Este documento presenta el levantamiento técnico del estado actual del proyecto **Sistema de Gestión Académica** a partir de la inspección directa de su código fuente en Python. El objetivo es establecer una línea base precisa de sus clases, atributos, reglas de negocio, relaciones entre objetos, almacenamiento temporal y limitaciones, como insumo directo para diseñar la base de datos relacional en **PostgreSQL** y preparar la futura migración hacia persistencia permanente y una **API REST** (sin frameworks automáticos).

---

## 2. Arquitectura y organización actual del repositorio

La aplicación actual es un sistema de consola escrito en Python puro (sin dependencias externas), organizado por capas con separación de responsabilidades:

| Carpeta / Archivo | Rol arquitectónico | Contenido real |
| :--- | :--- | :--- |
| `modelos/` | Capa de dominio | Clases de negocio, jerarquías de herencia y validaciones de invariantes (`Persona`, `Profesor`, `Aprendiz`, `ModalidadCurso`, `FormacionTitulada`, `FormacionComplementaria`, `Curso`, `Inscripcion`, `Calificacion`). |
| `interfaces/` | Contratos y abstracciones | Interfaces abstractas (`ABC`) para repositorios (`IRepositorioLectura`, `IRepositorioEscritura`, `IRepositorio`), evaluación académica (`IEvaluador`, `ResultadoEvaluacion`) y generación de informes (`IGeneradorInforme`). |
| `infraestructura/` | Persistencia en memoria | Implementación genérica `RepositorioMemoria[T]` respaldada por un diccionario en RAM (`dict[str, T]`). |
| `servicios/` | Lógica de aplicación y dominio | Orquestador `GestionAcademica`, motor de cálculo `EvaluadorAcademico` y formateador de reportes `GeneradorInformesConsola`. |
| `main.py` | Capa de presentación (CLI) y composición | Ensamblaje de dependencias (`crear_gestion_academica`), carga de datos de prueba (`cargar_datos_prueba`) y menús interactivos por consola. |
| `tests/` | Pruebas automatizadas | Suite `unittest` (`TestSistemaGestionAcademica`) y clase auxiliar `ModalidadDualPrueba` que valida extensibilidad (OCP), unicidad, rangos de notas, umbrales de aprobación, autorización del portal del profesor e informes. |

---

## 3. Inventario detallado de clases, atributos y responsabilidades

### 3.1. Capa de dominio (`modelos/`)

#### `Persona` (`modelos/persona.py`)
Clase abstracta (`ABC`) que centraliza los datos básicos comunes a las personas del sistema.

- **Atributos privados (expuestos mediante `@property`):**
  - `__nombre: str` — cadena no vacía, sanitizada con `.strip()`.
  - `__documento: str` — identificador de documento no vacío, sanitizado con `.strip()`.
  - `__edad: int` — entero estricto (rechaza `bool`), restringido al rango `1 <= edad <= 120`.
- **Métodos:**
  - Getters y setters con validación para `nombre`, `documento` y `edad`.
  - `@abstractmethod obtener_rol(self) -> str`: contrato para identificar el rol concreto.
  - `@abstractmethod mostrar_informacion(self) -> str`: contrato para representación textual.
- **Responsabilidad:** encapsular y validar los atributos personales comunes, impidiendo instanciar una persona genérica sin rol definido.

#### `Profesor` (`modelos/profesor.py`)
Subclase concreta de `Persona`.

- **Atributos heredados:** `nombre`, `documento`, `edad`.
- **Atributos privados propios:**
  - `__profesion: str` — cadena no vacía.
  - `__codigo: str` — código institucional del docente, cadena no vacía (ej. `PROF-01`).
  - `__especialidad: str` — área de especialidad, cadena no vacía.
- **Métodos:**
  - Properties y setters validados para `profesion`, `codigo` y `especialidad`.
  - `obtener_rol() -> str`: retorna `"Profesor"`.
  - `mostrar_informacion() -> str`: retorna ficha resumida con rol, datos personales y perfil docente.
- **Responsabilidad:** representar a un docente habilitado para dictar cursos y evaluar aprendices en sus cursos asignados.

#### `Aprendiz` (`modelos/aprendiz.py`)
Subclase concreta de `Persona`.

- **Atributos heredados:** `nombre`, `documento`, `edad`.
- **Atributos privados propios:**
  - `__datos_contacto: str` — cadena no vacía. En los datos de prueba (`main.py`) almacena información compuesta en un solo campo, como `"luis.perez@correo.com | 3001112233"`, mientras que en las pruebas unitarias recibe únicamente un correo (`"luis@correo.com"`).
- **Métodos:**
  - Property y setter validado para `datos_contacto`.
  - `obtener_rol() -> str`: retorna `"Aprendiz"`.
  - `mostrar_informacion() -> str`: retorna ficha resumida con rol, datos personales y contacto.
- **Responsabilidad:** representar a un estudiante que puede inscribirse en uno o varios cursos y recibir calificaciones.

#### `ModalidadCurso`, `FormacionTitulada` y `FormacionComplementaria` (`modelos/modalidad.py`)
Jerarquía basada en abstracción (`ABC`) para clasificar los tipos de formación de un curso.

- **`ModalidadCurso(ABC)`:**
  - `@abstractmethod obtener_tipo(self) -> str`
  - `@abstractmethod obtener_descripcion(self) -> str`
  - `__str__(self) -> str`: delega en `obtener_tipo()`.
- **`FormacionTitulada(ModalidadCurso)`:**
  - Tipo: `"Formación Titulada"`.
  - Descripción: `"Programa orientado a la obtención de un título técnico o tecnológico."`.
- **`FormacionComplementaria(ModalidadCurso)`:**
  - Tipo: `"Formación Complementaria"`.
  - Descripción: `"Curso corto para fortalecer competencias específicas."`.
- **Responsabilidad:** modelar la modalidad como un objeto polimórfico extensible sin modificar la clase `Curso` (validado en pruebas mediante `ModalidadDualPrueba`).

#### `Curso` (`modelos/curso.py`)
Representa un curso o programa académico ofertado.

- **Atributos privados:**
  - `__codigo: str` — código único del curso, cadena no vacía (ej. `CUR-01`).
  - `__nombre: str` — nombre del curso, cadena no vacía.
  - `__descripcion: str` — descripción del curso, cadena no vacía.
  - `__duracion_horas: int` — entero positivo estricto (`> 0`, rechaza `bool`).
  - `__modalidad: ModalidadCurso` — instancia obligatoria de alguna subclase de `ModalidadCurso`.
  - `__profesor: Optional[Profesor]` — profesor asignado; inicia en `None` si no se suministra en la creación.
- **Métodos:**
  - Properties y setters validados para `codigo`, `nombre`, `descripcion`, `duracion_horas` y `modalidad`.
  - Property de solo lectura `profesor`.
  - `asignar_profesor(profesor: Profesor) -> None`: valida tipo `Profesor` y establece la asignación.
  - `mostrar_informacion() -> str`: muestra datos del curso, modalidad y profesor asignado (`"Sin asignar"` si es `None`).
- **Responsabilidad:** mantener la información estructural del curso, su modalidad obligatoria y su vínculo opcional con un profesor responsable.

#### `Inscripcion` (`modelos/inscripcion.py`)
Entidad asociativa que materializa la relación muchos a muchos entre `Aprendiz` y `Curso`, y actúa en memoria como contenedor de calificaciones.

- **Constante de clase:**
  - `ESTADOS_VALIDOS: tuple[str, ...] = ("Activa", "Finalizada", "Cancelada")`.
- **Atributos privados:**
  - `__aprendiz: Aprendiz` — referencia al objeto `Aprendiz` inscrito.
  - `__curso: Curso` — referencia al objeto `Curso`.
  - `__fecha_inscripcion: str` — fecha en formato ISO (`YYYY-MM-DD`, validada con `datetime.fromisoformat`; por defecto `date.today().isoformat()`).
  - `__estado: str` — uno de los valores de `ESTADOS_VALIDOS` (por defecto `"Activa"`).
  - `__calificaciones: list[Calificacion]` — lista interna mutable de calificaciones asociadas.
- **Métodos:**
  - `@staticmethod generar_clave(documento_aprendiz: str, codigo_curso: str) -> str`: construye la clave compuesta `"<documento>::<codigo>"`.
  - Properties de lectura: `clave`, `aprendiz`, `curso`, `calificaciones` (retorna copia defensiva `list(self.__calificaciones)`).
  - Properties con validación: `fecha_inscripcion`, `estado`.
  - `agregar_calificacion(calificacion: Calificacion) -> None`: verifica tipo `Calificacion` y coherencia entre `documento_aprendiz` / `codigo_curso` (insensible a mayúsculas con `.casefold()`) antes de anexar a la lista.
  - `modificar_calificacion(indice: int, nuevo_valor: float, nueva_descripcion: Optional[str] = None) -> Calificacion`: modifica una nota ubicándola por su índice posicional en la lista.
  - `mostrar_informacion() -> str`: representación textual de la inscripción.
- **Responsabilidad:** vincular un aprendiz con un curso sin duplicidad, registrar fecha/estado de matrícula y gestionar la colección de calificaciones asociadas.

#### `Calificacion` (`modelos/calificacion.py`)
Representa una evaluación individual obtenida por un aprendiz dentro de un curso.

- **Constantes de clase:**
  - `NOTA_MINIMA: float = 0.0`
  - `NOTA_MAXIMA: float = 5.0`
- **Atributos privados:**
  - `__codigo_curso: str` — cadena no vacía.
  - `__documento_aprendiz: str` — cadena no vacía.
  - `__descripcion: str` — nombre o concepto de la evaluación (ej. `"Parcial 1"`, `"Taller 1"`), cadena no vacía.
  - `__valor: float` — valor numérico (`int` o `float`, rechaza `bool`) convertido a `float`, validado en el intervalo `[0.0, 5.0]`.
- **Métodos:**
  - Properties y setters validados para los cuatro atributos.
  - `mostrar_informacion() -> str`: retorna `"<descripcion>: <valor:.2f>"`.
- **Responsabilidad:** validar el rango numérico y la descripción de cada nota registrada. *(Observación relevante para el modelado: en memoria repite `codigo_curso` y `documento_aprendiz` aunque ya está contenida dentro de `Inscripcion`.)*

---

### 3.2. Capa de interfaces (`interfaces/`)

| Archivo | Clase / Tipo | Atributos / Métodos | Responsabilidad |
| :--- | :--- | :--- | :--- |
| `interfaces/repositorios.py` | `IRepositorioLectura[T](ABC, Generic[T])` | `obtener_por_id(identificador: str)`, `listar_todos()`, `existe(identificador: str)` | Contrato exclusivo para operaciones de consulta. |
| `interfaces/repositorios.py` | `IRepositorioEscritura[T](ABC, Generic[T])` | `guardar(identificador: str, entidad: T)`, `actualizar(identificador: str, entidad: T)`, `eliminar(identificador: str)` | Contrato exclusivo para operaciones de escritura. |
| `interfaces/repositorios.py` | `IRepositorio[T]` | Hereda `IRepositorioLectura[T]` e `IRepositorioEscritura[T]` | Contrato CRUD completo genérico. |
| `interfaces/evaluacion.py` | `ResultadoEvaluacion` (`@dataclass(frozen=True)`) | `cantidad_calificaciones: int`, `promedio: float`, `cumple_minimo: bool`, `estado: str` | DTO inmutable con el resultado calculado del rendimiento académico. |
| `interfaces/evaluacion.py` | `IEvaluador(ABC)` | `calcular_promedio(...)`, `cumple_minimo_calificaciones(...)`, `determinar_estado(...)`, `evaluar(...)` | Contrato para estrategias de evaluación y cálculo de estado académico. |
| `interfaces/reportes.py` | `IGeneradorInforme(ABC)` | `generar_informe_curso(...)`, `generar_informe_aprendiz(...)`, `generar_informe_profesor(...)` | Contrato para renderizado de informes académicos. |

---

### 3.3. Capa de infraestructura (`infraestructura/`)

#### `RepositorioMemoria[T]` (`infraestructura/repositorio_memoria.py`)
Implementa `IRepositorio[T]`.

- **Atributos privados:** `__datos: dict[str, T] = {}`.
- **Métodos:** `_validar_identificador` (estático), `obtener_por_id`, `listar_todos`, `existe`, `guardar` (lanza `ValueError` si la clave existe), `actualizar` (lanza `KeyError` si no existe) y `eliminar` (lanza `KeyError` si no existe).
- **Responsabilidad:** persistir temporalmente entidades indexadas por una clave de texto (`str`) en la memoria RAM del proceso.

---

### 3.4. Capa de servicios (`servicios/`)

#### `EvaluadorAcademico` (`servicios/evaluador_academico.py`)
Implementa `IEvaluador`.

- **Constantes y atributos:** `MINIMO_CALIFICACIONES = 3`, `NOTA_MINIMA_APROBACION = 3.0`, `__minimo_calificaciones: int`, `__nota_minima_aprobacion: float`.
- **Métodos:**
  - `calcular_promedio(calificaciones)`: retorna `0.0` si está vacía; en caso contrario, `round(sum / len, 2)`.
  - `cumple_minimo_calificaciones(calificaciones)`: retorna `len(calificaciones) >= minimo`.
  - `determinar_estado(calificaciones)`: retorna `"Pendiente"` si hay menos del mínimo de notas; `"Aprobado"` si `promedio >= 3.0`; `"Reprobado"` en caso contrario.
  - `evaluar(calificaciones) -> ResultadoEvaluacion`: construye el DTO consolidado.
- **Responsabilidad:** encapsular las reglas de evaluación académica de forma desacoplada y parametrizable.

#### `GeneradorInformesConsola` (`servicios/generador_informes.py`)
Implementa `IGeneradorInforme`.

- **Métodos:** `_formatear_notas` (estático), `generar_informe_curso`, `generar_informe_aprendiz`, `generar_informe_profesor`.
- **Responsabilidad:** consolidar y formatear reportes en texto plano para salida por consola, apoyándose en `IEvaluador` para calcular métricas (aprobados, reprobados, pendientes, promedios por curso y promedio global del aprendiz).

#### `GestionAcademica` (`servicios/gestion_academica.py`)
Servicio coordinador principal del negocio.

- **Atributos privados (inyectados por constructor):** `__repo_profesores`, `__repo_aprendices`, `__repo_cursos`, `__repo_inscripciones`, `__evaluador`, `__generador_informes`.
- **Métodos públicos agrupados por capacidad:**
  - *Profesores:* `registrar_profesor`, `listar_profesores`, `buscar_profesor_por_documento`.
  - *Aprendices y personas:* `registrar_aprendiz`, `listar_aprendices`, `buscar_aprendiz_por_documento`, `listar_personas_sistema`.
  - *Cursos y asignaciones:* `registrar_curso`, `listar_cursos`, `buscar_curso_por_codigo`, `asignar_profesor_a_curso`, `obtener_cursos_de_profesor`.
  - *Inscripciones:* `inscribir_aprendiz`, `obtener_inscripcion`, `obtener_cursos_de_aprendiz`, `obtener_aprendices_de_curso`.
  - *Calificaciones y rendimiento:* `registrar_calificacion`, `modificar_calificacion`, `consultar_rendimiento_aprendiz_en_curso`, `consultar_rendimiento_por_curso`, `consultar_rendimiento_por_aprendiz`.
  - *Informes:* `generar_informe_curso`, `generar_informe_aprendiz`, `generar_informe_profesor`.
  - *Autorización del Portal del Profesor:* `validar_profesor_en_curso`, `obtener_aprendices_de_curso_profesor`, `registrar_calificacion_profesor`, `modificar_calificacion_profesor`, `consultar_rendimiento_curso_profesor`.
- **Métodos privados auxiliares:** `_obtener_inscripciones_de_curso`, `_obtener_inscripciones_de_aprendiz`.

---

## 4. Aplicación actual de POO y principios SOLID

### 4.1. Pilares de la Programación Orientada a Objetos

| Pilar | Evidencia concreta en el código fuente |
| :--- | :--- |
| **Encapsulamiento** | Atributos con *name mangling* (`__nombre`, `__documento`, `__edad`, `__codigo`, `__datos_contacto`, `__valor`, `__calificaciones`, `__datos`) protegidos mediante `@property` y setters con validación de tipo y dominio. `Inscripcion.calificaciones` retorna una copia defensiva de la lista. |
| **Abstracción** | Uso de `ABC` y `@abstractmethod` en `Persona`, `ModalidadCurso`, `IRepositorioLectura`, `IRepositorioEscritura`, `IRepositorio`, `IEvaluador` e `IGeneradorInforme`. |
| **Herencia** | `Profesor` y `Aprendiz` extienden `Persona`; `FormacionTitulada` y `FormacionComplementaria` extienden `ModalidadCurso`; `IRepositorio` compone por herencia múltiple `IRepositorioLectura` e `IRepositorioEscritura`. |
| **Polimorfismo** | `Profesor` y `Aprendiz` sobrescriben `obtener_rol()` y `mostrar_informacion()`, permitiendo que `GestionAcademica.listar_personas_sistema()` devuelva `list[Persona]` consumida uniformemente por `main.py`. De igual forma, `Curso` opera sobre cualquier implementación de `ModalidadCurso`. |

### 4.2. Principios SOLID

| Principio | Aplicación actual | Observación para la evolución |
| :--- | :--- | :--- |
| **SRP** (Responsabilidad Única) | Modelos validan invariantes; `RepositorioMemoria` almacena; `EvaluadorAcademico` evalúa; `GeneradorInformesConsola` formatea texto; `main.py` gestiona I/O de consola. | `GestionAcademica` concentra 23 métodos públicos de 6 subdominios; al migrar a PostgreSQL y API REST convendrá evaluar su partición en servicios más cohesivos o mantener casos de uso especializados. |
| **OCP** (Abierto/Cerrado) | `Curso` acepta nuevas subclases de `ModalidadCurso` sin modificarse (verificado con `ModalidadDualPrueba`). `IEvaluador` e `IGeneradorInforme` permiten nuevas estrategias. | Al pasar a base de datos, las modalidades deben gestionarse en una tabla catálogo (`modalidad`) para mantener OCP sin alterar el esquema de `curso`. |
| **LSP** (Sustitución de Liskov) | `Profesor` y `Aprendiz` sustituyen a `Persona`; las modalidades concretas sustituyen a `ModalidadCurso`; cualquier `IRepositorio[T]` sustituye a `RepositorioMemoria[T]`. | Los futuros repositorios PostgreSQL deberán respetar el contrato y excepciones esperadas sin romper a los consumidores. |
| **ISP** (Segregación de Interfaces) | Separación entre `IRepositorioLectura` e `IRepositorioEscritura`, además de interfaces pequeñas para `IEvaluador` e `IGeneradorInforme`. | Para SQL serán necesarias interfaces específicas por agregado con consultas filtradas (evitando traer todos los registros con `listar_todos()`). |
| **DIP** (Inversión de Dependencias) | `GestionAcademica` recibe repositorios, evaluador y generador de informes mediante inyección de dependencias en su constructor desde `crear_gestion_academica()`. | Esta decisión facilita enormemente el reemplazo de `RepositorioMemoria` por repositorios PostgreSQL con `psycopg` sin reescribir la lógica central. |

---

## 5. Relaciones actuales entre objetos en memoria

```text
Persona (ABC)
 ├── Profesor ◀──── (0..1) ──── Curso ──── (1) ────▶ ModalidadCurso (ABC)
 └── Aprendiz                     ▲                    ├── FormacionTitulada
        ▲                         │                    └── FormacionComplementaria
        │ (1)                     │ (1)
        └──────── Inscripcion ────┘
                      │ (1)
                      ▼ (0..N) [composición en lista __calificaciones]
                 Calificacion
```

Aspectos clave de las relaciones en memoria:

1. **Herencia `Persona` -> `Profesor` / `Aprendiz`:** se materializa solo a nivel de clases Python. Al no existir un repositorio de `Persona`, cada rol se almacena en un repositorio separado.
2. **Asociación `Curso` -> `ModalidadCurso`:** obligatoria (`1` a `1` por instancia de curso; múltiples cursos pueden instanciar la misma clase de modalidad).
3. **Asociación `Curso` -> `Profesor`:** opcional (`0..1` del lado de profesor en el curso; `0..N` cursos por profesor). Se consulta recorriendo todos los cursos y comparando `curso.profesor.documento`.
4. **Relación `Aprendiz` N:M `Curso` mediante `Inscripcion`:** cada objeto `Inscripcion` guarda referencias directas en memoria a las instancias de `Aprendiz` y `Curso`. La unicidad se controla con la clave `"<documento_aprendiz>::<codigo_curso>"`.
5. **Composición `Inscripcion` -> `Calificacion`:** `Calificacion` no tiene repositorio propio; vive exclusivamente dentro de la lista `Inscripcion.__calificaciones`.

---

## 6. Almacenamiento temporal en memoria

En `main.py` (`crear_gestion_academica`), la aplicación instancia cuatro contenedores independientes de `RepositorioMemoria`:

| Instancia de repositorio | Tipo almacenado | Clave en diccionario (`dict[str, T]`) | Mecanismo de unicidad adicional |
| :--- | :--- | :--- | :--- |
| `repo_profesores` | `Profesor` | `profesor.documento` | Recorrido lineal en `GestionAcademica` para validar unicidad de `profesor.codigo` insensible a mayúsculas (`.casefold()`). |
| `repo_aprendices` | `Aprendiz` | `aprendiz.documento` | Clave única en el diccionario. |
| `repo_cursos` | `Curso` | `curso.codigo` | Recorrido lineal en `GestionAcademica` para validar unicidad de `curso.codigo` con `.casefold()`. |
| `repo_inscripciones` | `Inscripcion` | `f"{aprendiz.documento}::{curso.codigo}"` | Búsqueda directa por clave y respaldo buscando código canónico del curso. |

Las entidades `ModalidadCurso` (clases sin tabla) y `Calificacion` (lista embebida dentro de `Inscripcion`) no poseen repositorio propio. Al finalizar el proceso de Python, todos los datos en memoria RAM se pierden por completo.

---

## 7. Operaciones actuales de los usuarios

Según los flujos implementados en `main.py` y `GestionAcademica`, el sistema soporta actualmente las siguientes operaciones:

| Módulo | Operaciones disponibles en consola | Reglas de negocio aplicadas |
| :--- | :--- | :--- |
| **1. Gestión de Profesores** | Registrar profesor, listar profesores, buscar profesor por documento. | Documento único entre profesores; código institucional único (insensible a mayúsculas); edad entre 1 y 120. |
| **2. Gestión de Aprendices** | Registrar aprendiz, listar aprendices, buscar aprendiz por documento. | Documento único entre aprendices; edad entre 1 y 120; datos de contacto no vacíos. |
| **3. Gestión de Cursos** | Registrar curso, asignar profesor a curso, listar cursos, buscar curso por código, consultar cursos de un profesor. | Código de curso único (insensible a mayúsculas); duración en horas positiva; modalidad obligatoria; profesor opcional al crear y validado contra registrados al asignar. |
| **4. Gestión de Inscripciones** | Inscribir aprendiz en curso, consultar cursos de un aprendiz, consultar aprendices inscritos en un curso. | Existencia previa de aprendiz y curso; bloqueo de inscripciones duplicadas para el mismo par `(aprendiz, curso)`; fecha ISO (por defecto hoy) y estado inicial `"Activa"`. |
| **5. Calificaciones y Rendimiento** | Registrar una o varias calificaciones, modificar calificación por índice, consultar promedio y estado académico, generar informe por curso, generar informe por aprendiz. | Notas estrictamente entre `0.0` y `5.0`; mínimo `3` calificaciones para definir estado definitivo (`"Pendiente"` si `< 3`, `"Aprobado"` si promedio `>= 3.0`, `"Reprobado"` si `< 3.0`); promedio redondeado a 2 decimales; se permiten 3 o más notas. |
| **6. Portal del Profesor** | Acceso con documento del profesor; consultar sus cursos asignados, ver aprendices de uno de sus cursos, registrar/modificar calificaciones en sus cursos, consultar promedios de sus cursos, generar informe académico del profesor. | Autorización explícita (`validar_profesor_en_curso`): lanza `PermissionError` si el profesor intenta consultar o calificar un curso que no tiene asignado. |
| **7. Listado general de personas** | Listar todas las personas del sistema (profesores y aprendices). | Aplica polimorfismo sobre `list[Persona]` invocando `mostrar_informacion()`. |
| **8. Datos de prueba** | Cargar conjunto inicial de ejemplo (2 profesores, 3 aprendices, 3 cursos, asignaciones, 5 inscripciones y sus notas). | Operación idempotente en memoria: ignora registros ya existentes capturando `ValueError`. |

---

## 8. Brechas y limitaciones frente a la migración a PostgreSQL y API REST

La inspección del código reveló brechas concretas que el nuevo diseño de base de datos relacional y las fases posteriores deben resolver:

1. **Volatilidad total de los datos:** toda la información reside en diccionarios en RAM (`RepositorioMemoria`) y desaparece al cerrar el programa.
2. **Ausencia de identidad única global para `Persona`:** al mantener `repo_profesores` y `repo_aprendices` completamente separados, el sistema actual **no impide** registrar el mismo número de documento como profesor y como aprendiz con nombres o edades duplicados e incluso contradictorios. La tabla `persona` con `documento UNIQUE` resuelve esta brecha de raíz.
3. **Atributo compuesto en `Aprendiz.datos_contacto`:** en `main.py` se almacenan correo electrónico y teléfono concatenados en una sola cadena (`"correo | telefono"`), lo que impide búsquedas, validaciones individuales o indexación en SQL y vulnera la Primera Forma Normal (1FN).
4. **Redundancia estructural en `Calificacion`:** cada instancia guarda `codigo_curso` y `documento_aprendiz` de forma duplicada respecto a su `Inscripcion` contenedora, obligando a validaciones manuales de coherencia en `Inscripcion.agregar_calificacion()`. En PostgreSQL basta una única clave foránea `id_inscripcion`.
5. **Identificación posicional frágil para modificar calificaciones:** `modificar_calificacion()` recibe un índice de lista (`0, 1, 2...`). En una API REST concurrente, los índices posicionales son inseguros (pueden desplazarse tras eliminaciones o inserciones simultáneas); cada calificación requiere una clave primaria persistente (`id_calificacion`).
6. **Dependencia de claves naturales mutables y `float` binario:**
   - Usar `documento` o `codigo` como clave primaria directa complica las actualizaciones en cascada y las rutas REST cuando cambia un código institucional; es preferible usar claves subrogadas (`SERIAL` / `INTEGER`) manteniendo restricciones `UNIQUE` sobre las claves naturales.
   - Almacenar notas como `float` binario introduce errores de representación en punto flotante; PostgreSQL permite `NUMERIC(3,2)` con aritmética decimal exacta.
7. **Consultas por barrido completo en memoria (*full scans*):** operaciones como `obtener_cursos_de_profesor`, `obtener_cursos_de_aprendiz`, `obtener_aprendices_de_curso` y las verificaciones de unicidad insensibles a mayúsculas llaman a `listar_todos()` y filtran en Python. Con SQL deben trasladarse a consultas indexadas con `WHERE`, `JOIN` e índices únicos funcionales (`LOWER(codigo)`).
8. **Operaciones CRUD y ciclo de vida incompletos:** aunque `IRepositorioEscritura` define `actualizar` y `eliminar`, `GestionAcademica` aún no expone actualización/eliminación de profesores, aprendices o cursos, ni cambio de estado de inscripciones (`Activa` -> `Finalizada` / `Cancelada`), ni eliminación de calificaciones. El esquema de base de datos debe soportar estas operaciones con reglas claras de integridad referencial (`ON DELETE RESTRICT` / `SET NULL` / `CASCADE`).
9. **Almacenamiento de `edad` frente a fecha de nacimiento:** el dominio actual captura `edad` como entero (`1..120`). En persistencia permanente, la edad se desactualiza con el paso del tiempo; en Fase 1 se mantiene `edad` para garantizar compatibilidad exacta con el modelo actual, documentando su consideración evolutiva hacia `fecha_nacimiento` en las decisiones de diseño.
10. **Falta de concurrencia, transacciones y trazabilidad temporal:** el almacenamiento en memoria es monousuario, sin control transaccional ACID ni marcas de tiempo (`creado_en`, `actualizado_en`). Una API REST multiusuario exige transacciones ACID, control de concurrencia (MVCC en PostgreSQL) y auditoría básica.
11. **Seguridad y serialización orientadas a consola:** el Portal del Profesor valida identidad únicamente ingresando el número de documento (sin credenciales ni tokens) y `GeneradorInformesConsola` retorna cadenas formateadas para terminal. En las fases posteriores de la API REST se incorporarán respuestas JSON estructuradas (nuevas implementaciones de contratos gracias a DIP/OCP) y mecanismos formales de autenticación/autorización.
