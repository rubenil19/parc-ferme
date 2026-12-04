import os
import secrets
import sqlite3
from functools import wraps
from pathlib import Path

from flask import (
    Flask, abort, flash, g, redirect, render_template, request, session, url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__, instance_relative_config=True)
app.config.update(
    SECRET_KEY=os.environ.get("PARC_FERME_SECRET") or secrets.token_hex(32),
    DATABASE=Path(app.instance_path) / "parc_ferme.sqlite3",
    MAX_CONTENT_LENGTH=64 * 1024,
    SESSION_COOKIE_SAMESITE="Lax",
)

CATEGORIAS = ("Grandes Premios", "Pilotos", "Escuderías", "Reglamento")


# SQLite reutiliza la misma conexión durante una petición.
def obtener_bd():
    if "bd" not in g:
        g.bd = sqlite3.connect(app.config["DATABASE"])
        g.bd.row_factory = sqlite3.Row
        g.bd.execute("PRAGMA foreign_keys = ON")
    return g.bd


@app.teardown_appcontext
def cerrar_bd(error):
    conexion = g.pop("bd", None)
    if conexion is not None:
        conexion.close()


@app.cli.command("init-db")
def crear_bd():
    """Crea las tablas necesarias y conserva los datos existentes."""
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    with app.open_resource("schema.sql") as esquema:
        obtener_bd().executescript(esquema.read().decode("utf-8"))
    print("Base de datos preparada.")


# Se recupera la cuenta de la sesión y se comprueba el token de los formularios.
@app.before_request
def preparar_peticion():
    if request.endpoint == "static":
        return

    g.usuario = None
    if "usuario_id" in session:
        g.usuario = obtener_bd().execute(
            "SELECT id, nombre, correo, contrasena FROM usuarios WHERE id = ?",
            (session["usuario_id"],),
        ).fetchone()

    if request.method == "POST":
        esperado = session.get("csrf", "")
        recibido = request.form.get("csrf", "")
        if not esperado or not secrets.compare_digest(
            esperado.encode("utf-8"), recibido.encode("utf-8")
        ):
            abort(400)


@app.context_processor
def datos_comunes():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(32)
    return {"csrf": session["csrf"], "categorias": CATEGORIAS}


def requiere_sesion(vista):
    @wraps(vista)
    def comprobar_sesion(*args, **kwargs):
        if g.usuario is None:
            flash("Inicia sesión para entrar al foro.", "error")
            return redirect(url_for("login"))
        return vista(*args, **kwargs)
    return comprobar_sesion


@app.get("/")
def inicio():
    return render_template("inicio.html")


# El registro valida los datos y guarda únicamente el hash de la contraseña.
@app.route("/registro", methods=["GET", "POST"])
def registro():
    if g.usuario is not None:
        return redirect(url_for("feed"))

    nombre = ""
    correo = ""
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        correo = request.form.get("correo", "").strip().lower()
        contrasena = request.form.get("contrasena", "")
        partes = correo.split("@")
        if not 2 <= len(nombre) <= 40:
            flash("El nombre debe tener entre 2 y 40 caracteres.", "error")
        elif (
            len(correo) > 254 or len(partes) != 2 or not partes[0]
            or "." not in partes[1].strip(".")
            or any(caracter.isspace() for caracter in correo)
        ):
            flash("Introduce un correo válido.", "error")
        elif not 8 <= len(contrasena) <= 128:
            flash("La contraseña debe tener entre 8 y 128 caracteres.", "error")
        else:
            conexion = obtener_bd()
            try:
                with conexion:
                    conexion.execute(
                        "INSERT INTO usuarios (nombre, correo, contrasena) VALUES (?, ?, ?)",
                        (nombre, correo, generate_password_hash(contrasena)),
                    )
            except sqlite3.IntegrityError:
                flash("Ya existe una cuenta con ese correo.", "error")
            else:
                flash("Cuenta creada. Ya puedes iniciar sesión.", "exito")
                return redirect(url_for("login"))

    return render_template("registro.html", nombre=nombre, correo=correo)


# La sesión conserva el identificador de la cuenta tras comprobar las credenciales.
@app.route("/login", methods=["GET", "POST"])
def login():
    if g.usuario is not None:
        return redirect(url_for("feed"))

    correo = ""
    if request.method == "POST":
        correo = request.form.get("correo", "").strip().lower()
        contrasena = request.form.get("contrasena", "")
        usuario = obtener_bd().execute(
            "SELECT id, contrasena FROM usuarios WHERE correo = ?", (correo,),
        ).fetchone()
        if (
            usuario is not None and len(contrasena) <= 128
            and check_password_hash(usuario["contrasena"], contrasena)
        ):
            session.clear()
            session["usuario_id"] = usuario["id"]
            return redirect(url_for("feed"))
        flash("El correo o la contraseña son incorrectos.", "error")

    return render_template("login.html", correo=correo)


@app.post("/logout")
@requiere_sesion
def logout():
    session.clear()
    return redirect(url_for("inicio"))


# Se comprueba la contraseña actual antes de guardar la nueva.
@app.route("/perfil", methods=["GET", "POST"])
@requiere_sesion
def perfil():
    if request.method == "POST":
        actual = request.form.get("actual", "")
        nueva = request.form.get("nueva", "")
        confirmar = request.form.get("confirmar", "")
        if len(actual) > 128 or not check_password_hash(g.usuario["contrasena"], actual):
            flash("La contraseña actual es incorrecta.", "error")
        elif not 8 <= len(nueva) <= 128:
            flash("La nueva contraseña debe tener entre 8 y 128 caracteres.", "error")
        elif nueva != confirmar:
            flash("Las contraseñas nuevas no coinciden.", "error")
        else:
            conexion = obtener_bd()
            with conexion:
                cursor = conexion.execute(
                    "UPDATE usuarios SET contrasena = ? WHERE id = ? AND contrasena = ?",
                    (generate_password_hash(nueva), g.usuario["id"], g.usuario["contrasena"]),
                )
            if cursor.rowcount == 0:
                flash("La contraseña ha cambiado. Comprueba la contraseña actual.", "error")
                return redirect(url_for("perfil"))
            flash("Contraseña actualizada.", "exito")
            return redirect(url_for("perfil"))

    return render_template("perfil.html")


# El feed une las publicaciones con sus autores y calcula el resumen.
@app.get("/foro")
@requiere_sesion
def feed():
    categoria = request.args.get("categoria", "")
    if categoria and categoria not in CATEGORIAS:
        abort(400)
    consulta = """
        SELECT p.id, p.titulo, p.categoria, p.fecha, u.nombre AS autor,
               substr(p.contenido, 1, 180) AS resumen,
               length(p.contenido) AS longitud,
               (SELECT count(*) FROM comentarios c WHERE c.publicacion_id = p.id) AS respuestas
        FROM publicaciones p JOIN usuarios u ON p.autor_id = u.id
    """
    parametros = ()
    if categoria:
        consulta += " WHERE p.categoria = ?"
        parametros = (categoria,)
    consulta += " ORDER BY p.fecha DESC, p.id DESC"
    publicaciones = obtener_bd().execute(consulta, parametros).fetchall()
    return render_template("feed.html", publicaciones=publicaciones, categoria=categoria)
