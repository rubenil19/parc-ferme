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

