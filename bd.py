"""
bd.py  -  Modulo de acceso a la base de datos (Supabase)

Tabla requerida en Supabase:
  CREATE TABLE usuarios (
    id           UUID        DEFAULT gen_random_uuid() PRIMARY KEY,
    nombre       TEXT        NOT NULL,
    apellido     TEXT        NOT NULL,
    usuario      TEXT        NOT NULL UNIQUE,
    contrasena   TEXT        NOT NULL,
    face_encoding TEXT       NOT NULL,
    creado_en    TIMESTAMPTZ DEFAULT now()
  );
"""

import json
import bcrypt
from supabase import create_client, Client
from config import SUPABASE_URL, SUPABASE_KEY


def _cliente() -> Client:
    """Crea y retorna un cliente de Supabase."""
    return create_client(SUPABASE_URL, SUPABASE_KEY)


# -------------------------------------------------------
# Operaciones de usuario
# -------------------------------------------------------

def usuario_existe(nombre_usuario: str) -> bool:
    """Retorna True si el nombre de usuario ya esta registrado."""
    res = _cliente().table("usuarios").select("id").eq("usuario", nombre_usuario).execute()
    return len(res.data) > 0


def registrar_usuario(nombre: str, apellido: str, usuario: str,
                      contrasena: str, face_encoding) -> bool:
    """
    Inserta un nuevo usuario en la base de datos.
    face_encoding: numpy array de 128 dimensiones generado por face_recognition.
    Retorna True si se guardo correctamente.
    """
    hash_pass = bcrypt.hashpw(
        contrasena.encode("utf-8"), bcrypt.gensalt()
    ).decode("utf-8")

    enc_json = json.dumps(face_encoding.tolist())

    _cliente().table("usuarios").insert({
        "nombre":        nombre,
        "apellido":      apellido,
        "usuario":       usuario,
        "contrasena":    hash_pass,
        "face_encoding": enc_json,
    }).execute()
    return True


def obtener_todos_usuarios() -> list:
    """
    Retorna la lista de todos los usuarios con sus encodings.
    Cada elemento es un dict con:
        id, nombre, apellido, usuario, face_encoding (JSON string)
    """
    res = _cliente().table("usuarios").select(
        "id, nombre, apellido, usuario, face_encoding"
    ).execute()
    return res.data


def verificar_credenciales(usuario: str, contrasena: str):
    """
    Valida usuario y contrasena.
    Retorna el dict completo del usuario si son correctos, None si no.
    """
    res = _cliente().table("usuarios").select("*").eq("usuario", usuario).execute()
    if not res.data:
        return None
    user = res.data[0]
    if bcrypt.checkpw(contrasena.encode("utf-8"), user["contrasena"].encode("utf-8")):
        return user
    return None
