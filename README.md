# Sistema de Gestión Académica

Aplicación de consola hecha en Python puro (sin frameworks ni librerías externas) para administrar profesores, aprendices, cursos, inscripciones y calificaciones. Los datos se guardan temporalmente en memoria mientras el programa está en ejecución.

El proyecto se estructuró aplicando los 4 pilares de la Programación Orientada a Objetos, los 5 principios SOLID y un flujo de trabajo basado en Git Flow.

## Qué permite hacer

- Registrar, listar y buscar profesores (validando que no se repita el documento ni el código).
- Registrar, listar y buscar aprendices, además de ver un listado general de todas las personas del sistema.
- Crear cursos en modalidad de Formación Titulada o Formación Complementaria y asignarles un profesor.
- Inscribir aprendices en varios cursos y consultar tanto los cursos de un aprendiz como los aprendices de un curso, sin permitir inscripciones repetidas.
- Registrar 3 o más calificaciones por inscripción (entre 0.0 y 5.0), modificar notas, calcular el promedio a 2 decimales y definir si aprueba (nota mínima 3.0), reprueba o queda pendiente.
- Generar informes académicos en consola por curso, por aprendiz y por profesor.
- Entrar al Portal del Profesor con el documento del docente, donde solo puede consultar y calificar los cursos que tiene asignados.
- Cargar datos de prueba desde el menú principal para probar todo sin tener que llenar los registros a mano.

## Estructura del proyecto

```text
sistema-gestion-academica/
├── main.py
├── README.md
├── docs/
│   └── fase1/
│       ├── 01-analisis-sistema-actual.md
│       ├── 02-modelo-conceptual-y-mer.md
│       ├── 03-modelo-relacional-y-diccionario.md
│       ├── 04-normalizacion.md
│       ├── 05-decisiones-de-diseno-y-sgbd.md
│       └── diagrama-mer.dbml
├── interfaces/
│   ├── repositorios.py
│   ├── evaluacion.py
│   └── reportes.py
├── modelos/
│   ├── persona.py
│   ├── profesor.py
│   ├── aprendiz.py
│   ├── modalidad.py
│   ├── curso.py
│   ├── inscripcion.py
│   └── calificacion.py
├── infraestructura/
│   └── repositorio_memoria.py
├── servicios/
│   ├── gestion_academica.py
│   ├── evaluador_academico.py
│   └── generador_informes.py
└── tests/
    └── test_sistema_academico.py
```

## Cómo ejecutarlo

Requiere Python 3.10 o superior. Desde la carpeta raíz del proyecto:

```bash
python main.py
```

Si quieres probar rápidamente las opciones del menú, usa la opción `8. Cargar datos de prueba`. Esto crea dos profesores (`1001` y `1002`), tres aprendices (`2001`, `2002` y `2003`), tres cursos (`CUR-01`, `CUR-02` y `CUR-03`), sus inscripciones y varias notas de ejemplo.

Para correr las pruebas unitarias:

```bash
python -m unittest discover -s tests -v
```

## POO en el proyecto

- **Encapsulamiento:** Los atributos internos de los modelos son privados (`__nombre`, `__documento`, `__edad` en `Persona`; `__profesion`, `__codigo`, `__especialidad` en `Profesor`; `__datos_contacto` en `Aprendiz`; `__valor` en `Calificacion`; `__calificaciones` en `Inscripcion`; `__datos` en `RepositorioMemoria`). El acceso y las validaciones se manejan con `@property` y setters. En `Inscripcion`, `calificaciones` devuelve una copia de la lista para que no se modifique por fuera.
- **Abstracción:** Se usaron clases abstractas (`ABC`) para definir lo mínimo que necesita cada componente sin exponer detalles internos: `Persona`, `ModalidadCurso`, `IRepositorioLectura`, `IRepositorioEscritura`, `IRepositorio`, `IEvaluador` e `IGeneradorInforme`.
- **Herencia:** `Profesor` y `Aprendiz` heredan atributos y validaciones de `Persona`. `FormacionTitulada` y `FormacionComplementaria` heredan de `ModalidadCurso`, e `IRepositorio` combina `IRepositorioLectura` e `IRepositorioEscritura`.
- **Polimorfismo:** Tanto `Profesor` como `Aprendiz` sobrescriben `obtener_rol()` y `mostrar_informacion()`. En `GestionAcademica.listar_personas_sistema()` se devuelven ambos como `list[Persona]` y el menú los imprime usando el mismo método. Lo mismo pasa con `Curso` al trabajar con cualquier subclase de `ModalidadCurso`.

## Principios SOLID

- **SRP (Responsabilidad Única):** Cada clase cumple una tarea concreta. Los archivos en `modelos/` validan los datos de dominio, `RepositorioMemoria` solo guarda y busca en memoria, `EvaluadorAcademico` calcula promedios y estados, `GeneradorInformesConsola` arma los reportes, `GestionAcademica` coordina las reglas del negocio y `main.py` maneja la consola.
- **OCP (Abierto/Cerrado):** `Curso` depende de `ModalidadCurso`, así que si mañana se necesita otra modalidad (como formación virtual o dual) basta con crear una nueva subclase sin tocar el código de `Curso`.
- **LSP (Sustitución de Liskov):** Cualquier objeto `Profesor` o `Aprendiz` puede usarse donde se espera una `Persona`, y cualquier modalidad concreta funciona igual dentro de `Curso` sin alterar su comportamiento.
- **ISP (Segregación de Interfaces):** En `interfaces/repositorios.py` se separó la lectura (`IRepositorioLectura`) de la escritura (`IRepositorioEscritura`), y `IRepositorio` las une cuando hace falta CRUD completo. Evaluación (`IEvaluador`) y reportes (`IGeneradorInforme`) también tienen interfaces pequeñas e independientes.
- **DIP (Inversión de Dependencias):** `GestionAcademica` no crea repositorios ni servicios concretos por dentro; los recibe en el constructor a través de sus interfaces (`IRepositorio`, `IEvaluador` e `IGeneradorInforme`), inyectados desde `crear_gestion_academica()` en `main.py`.

## Documentación técnica — Fase 1: Análisis y diseño de base de datos

La carpeta [`docs/fase1/`](docs/fase1/) contiene el análisis del aplicativo actual y el diseño de la base de datos relacional en **PostgreSQL** que soportará la futura migración a persistencia permanente y API REST:

1. [01. Análisis del sistema actual](docs/fase1/01-analisis-sistema-actual.md) — Inventario de clases, atributos, métodos, aplicación de POO y SOLID, almacenamiento en memoria, operaciones y brechas.
2. [02. Modelo conceptual y MER](docs/fase1/02-modelo-conceptual-y-mer.md) — Entidades, relaciones, cardinalidades (resolución N:M mediante `Inscripcion`) y diagrama MER en Mermaid.
   - Diagrama exportable para [dbdiagram.io](https://dbdiagram.io): [`diagrama-mer.dbml`](docs/fase1/diagrama-mer.dbml).
3. [03. Modelo relacional y diccionario de datos](docs/fase1/03-modelo-relacional-y-diccionario.md) — Esquema SQL en PostgreSQL, reglas `ON DELETE` / `ON UPDATE` y diccionario completo de todas las tablas.
4. [04. Análisis de normalización](docs/fase1/04-normalizacion.md) — Aplicación de 1FN, 2FN y 3FN con ejemplos concretos de anomalías evitadas.
5. [05. Decisiones de diseño y selección del SGBD](docs/fase1/05-decisiones-de-diseno-y-sgbd.md) — Justificación de PostgreSQL y decisiones clave de arquitectura de datos.

## Flujo de ramas (Git Flow)

El repositorio está organizado con las siguientes ramas:

- `main`: rama principal con la estructura inicial y la versión 1.0 integrada desde `develop`.
- `develop`: rama de integración donde se fueron uniendo los módulos terminados con `git merge --no-ff`.
- Ramas `feature/*` creadas desde `develop`:
  - `feature/gestion-profesores`
  - `feature/gestion-aprendices`
  - `feature/gestion-cursos`
  - `feature/inscripciones`
  - `feature/calificaciones`

## Autor

Juan José Narváez
