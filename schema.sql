-- El esquema se puede ejecutar varias veces sin borrar los datos.
PRAGMA foreign_keys = ON;
BEGIN;

-- Datos de registro y credenciales de cada aficionado.
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL CHECK (length(nombre) BETWEEN 2 AND 40),
    correo TEXT NOT NULL COLLATE NOCASE UNIQUE,
    contrasena TEXT NOT NULL
);

-- Cada publicación pertenece a la cuenta que abrió el debate.
CREATE TABLE IF NOT EXISTS publicaciones (
    id INTEGER PRIMARY KEY,
    titulo TEXT NOT NULL CHECK (length(titulo) BETWEEN 5 AND 120),
    contenido TEXT NOT NULL CHECK (length(contenido) BETWEEN 10 AND 5000),
    categoria TEXT NOT NULL CHECK (categoria IN ('Grandes Premios', 'Pilotos', 'Escuderías', 'Reglamento')),
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    autor_id INTEGER NOT NULL REFERENCES usuarios(id)
);

-- Cada comentario identifica tanto a su autor como al debate.
CREATE TABLE IF NOT EXISTS comentarios (
    id INTEGER PRIMARY KEY,
    contenido TEXT NOT NULL CHECK (length(contenido) BETWEEN 1 AND 2000),
    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    autor_id INTEGER NOT NULL REFERENCES usuarios(id),
    publicacion_id INTEGER NOT NULL REFERENCES publicaciones(id)
);

CREATE INDEX IF NOT EXISTS idx_publicaciones_categoria ON publicaciones(categoria, fecha, id);
CREATE INDEX IF NOT EXISTS idx_comentarios_publicacion ON comentarios(publicacion_id, fecha, id);

COMMIT;
