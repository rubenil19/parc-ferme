
# Parc Fermé — Foro de Fórmula 1

Proyecto de Flask para la U.T.3 de IAW (Implantación de Aplicaciones Web). Es un foro para aficionados a la Fórmula 1 en el que podemos abrir debates, comentar publicaciones y hablar sobre carreras, pilotos, escuderías y reglamento.

## Requisitos

- Python 3.10 o superior (recomendado).
- pip.
- Flask 3.1 o superior, inferior a la versión 4 (se instala desde `requirements.txt`).
- SQLite (incluido en Python, no hace falta instalar un servidor de bases de datos).

## Cómo ejecutarlo en Windows

Abre una terminal dentro de la carpeta `parc_ferme` (donde está `app.py`) y ejecuta:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m flask --app app init-db
python -m flask --app app run
```

## Cómo ejecutarlo en Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m flask --app app init-db
python -m flask --app app run
```

Después abre `http://127.0.0.1:5000` en el navegador.

El comando `init-db` crea las tablas necesarias si no existen. Se puede ejecutar varias veces sin borrar los datos que ya estén guardados.

Variables de entorno (son opcionales):

- `PARC_FERME_SECRET`: clave con la que se firma la cookie de sesión. Si no se define, se genera una aleatoria cada vez que se inicia la aplicación, por lo que las sesiones anteriores dejan de ser válidas al reiniciarla.
- `FLASK_DEBUG=1`: activa el modo debug (solo para probar en local). También se puede iniciar con `python -m flask --app app run --debug`.

## Qué hace

- Registro de usuarios, inicio y cierre de sesión.
- Creación y consulta de debates sobre Fórmula 1.
- Filtros por categoría: Grandes Premios, Pilotos, Escuderías y Reglamento.
- Ordenación de los debates del más reciente al más antiguo.
- Comentarios en las publicaciones, ordenados del más antiguo al más reciente.
- Perfil personal con los datos de registro y opción de cambiar la contraseña.
- Página de inicio pública con información sobre la temporada 2026 y el calendario de 2027.
- Formularios por POST con validación en el navegador y en el servidor.
- Mensajes de confirmación y de error.
- Almacenamiento de usuarios, publicaciones y comentarios en SQLite.
- Contraseñas guardadas mediante hash y consultas SQL parametrizadas.
- Protección de los formularios mediante tokens CSRF y acceso al foro reservado a usuarios registrados con sesión iniciada.
- Páginas de error 400, 404, 413 y 503.
- Diseño responsive con plantillas Jinja2 y CSS.

### Menú superior

La barra de arriba aparece en todas las páginas y cambia según si hemos iniciado sesión o no:

- **Parc Fermé** (logo, arriba a la izquierda): lleva siempre a la página de inicio.
- **Iniciar sesión**: abre el formulario para acceder a una cuenta existente.
- **Registrarse**: abre el formulario para crear una cuenta nueva.
- **Foro**: muestra todos los debates (solo con sesión iniciada).
- **Mi perfil**: permite consultar los datos de nuestra cuenta y cambiar la contraseña.
- **Cerrar sesión**: sale de la cuenta y vuelve a la página de inicio.

### Página principal (Inicio)

1. **Cabecera de presentación**: introduce el foro y permite registrarse, iniciar sesión o entrar directamente al foro si ya estamos identificados.
2. **Mundial 2026**: muestra información sobre la situación del campeonato de pilotos.
3. **Horizonte 2027**: presenta algunas novedades del calendario de la siguiente temporada y un enlace a la página oficial de Fórmula 1.
4. **Elige tu debate**: muestra las cuatro categorías del foro. Con sesión iniciada podemos entrar directamente en cada una.

La información deportiva de esta página está escrita en la plantilla HTML y no se actualiza automáticamente.

### Registro e inicio de sesión

Para participar en el foro primero hay que crear una cuenta.

| Campo | Obligatorio | Qué poner |
|-------|-------------|-----------|
| Nombre de usuario | Sí | Entre 2 y 40 caracteres |
| Correo electrónico | Sí | Un correo válido de hasta 254 caracteres que no esté registrado |
| Contraseña | Sí | Entre 8 y 128 caracteres |

- **Registrarme**: valida los datos, crea la cuenta y lleva al formulario de inicio de sesión.
- **Entrar al foro**: comprueba el correo y la contraseña. Si son correctos, abre el foro.
- Si los datos no son válidos o el correo ya existe, aparece un mensaje explicando el error.

### Foro (Debates)

1. **Nuevo debate**: abre el formulario para crear una publicación.
2. **Filtros por categoría**: permiten ver todos los debates o solo los de Grandes Premios, Pilotos, Escuderías o Reglamento.
3. **Tarjetas de debate**: cada tarjeta muestra la categoría, la fecha, el título, un resumen de hasta 180 caracteres, el autor y el número de comentarios.
4. Al pulsar sobre el título se abre la publicación completa con sus comentarios.
5. Si no hay debates en el foro o en la categoría seleccionada, aparece un mensaje y un botón para crear uno.

### Formulario (nuevo debate)

| Campo | Obligatorio | Qué poner |
|-------|-------------|-----------|
| Título | Sí | Entre 5 y 120 caracteres |
| Categoría | Sí | Se elige una de las cuatro categorías del foro |
| Contenido | Sí | Entre 10 y 5000 caracteres |

- **Publicar debate**: valida los datos, guarda la publicación y abre el debate recién creado.
- Si algo falla, el formulario conserva los datos escritos y muestra el error.
- **← Volver al foro**: permite salir sin publicar nada.

### Detalle de un debate y comentarios

Al entrar en un debate podemos leer todo su contenido, consultar el autor, la categoría y la fecha de publicación, y ver los comentarios de otros usuarios.

- **Añadir comentario**: permite escribir una respuesta de entre 1 y 2000 caracteres.
- **Publicar comentario**: guarda la respuesta y vuelve a la sección de comentarios del debate.
- Si todavía no hay respuestas, aparece un mensaje indicándolo.

### Mi perfil

En esta página podemos consultar nuestro nombre de usuario y correo electrónico, además de cambiar la contraseña.

| Campo | Obligatorio | Qué poner |
|-------|-------------|-----------|
| Contraseña actual | Sí | La contraseña que usamos para iniciar sesión |
| Nueva contraseña | Sí | Entre 8 y 128 caracteres |
| Repite la nueva contraseña | Sí | La misma contraseña nueva |

- **Guardar contraseña**: comprueba la contraseña actual, valida la nueva y la guarda si los datos son correctos.

### Mensajes y límites

- Los avisos indican si una acción se ha realizado correctamente o si hay algún error.
- Los formularios tienen un tamaño máximo de 64 KB.
- Si se intenta acceder al foro sin iniciar sesión, la aplicación lleva al formulario de acceso.
- Si se entra en una página o debate que no existe, aparece una página de error con botones para volver.
- Actualmente no hay opciones para editar o eliminar debates y comentarios desde el foro.

## Cómo se guardan los datos

A diferencia de una aplicación que guarda todos los datos en la sesión, Parc Fermé utiliza una base de datos SQLite situada en `instance/parc_ferme.sqlite3`. El archivo `schema.sql` contiene la estructura de las tres tablas:

| Tabla | Qué guarda |
|-------|------------|
| `usuarios` | Identificador, nombre, correo y hash de la contraseña |
| `publicaciones` | Identificador, título, contenido, categoría, fecha e identificador del autor |
| `comentarios` | Identificador, contenido, fecha e identificadores del autor y del debate |

Las publicaciones están relacionadas con sus autores y los comentarios con sus autores y publicaciones mediante claves foráneas. Los datos se conservan al cerrar el navegador o reiniciar Flask y se comparten entre los usuarios del mismo foro.

La sesión de Flask guarda el identificador del usuario que ha iniciado sesión (`session["usuario_id"]`) y un token CSRF para comprobar los formularios. Las contraseñas no se guardan en texto plano, sino mediante las funciones de hash de Werkzeug.

Lo bueno de SQLite es que no necesitamos instalar ni configurar un servidor de bases de datos. Para conservar los usuarios y debates hay que mantener el archivo de la base de datos. En una instalación pública habría que configurar una clave secreta fija y utilizar un servidor de producción con HTTPS.

## Estructura

parc_ferme/
├── app.py
├── schema.sql
├── requirements.txt
├── README.md
├── .gitignore
├── instance/
│   └── parc_ferme.sqlite3
├── templates/
│   ├── base.html
│   ├── inicio.html
│   ├── acceso.html
│   ├── registro.html
│   ├── login.html
│   ├── feed.html
│   ├── nueva.html
│   ├── detalle.html
│   ├── perfil.html
│   ├── avisos.html
│   └── error.html
└── static/
    ├── estilos.css
    ├── monoplaza.webp
    └── fonts/
        └── Fuentes Barlow Condensed e Inter (.woff2)
