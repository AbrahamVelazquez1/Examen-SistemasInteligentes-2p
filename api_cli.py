"""
api_cli.py
Puente CLI entre interfaz Java y logica Python (BD + reconocimiento).

Salida estandar en formato simple por linea:
  OK|...
  ERR|...

Comandos:
  list_users
  register <nombre> <apellido> <usuario> <contrasena> <ruta_imagen>
  verify_manual <usuario> <contrasena>
    identify_face <ruta_imagen> <id_objetivo>
"""

from __future__ import annotations

import sys
import cv2

import bd
from reconocimiento import obtener_encoding_desde_frame, identificar_rostro


def _out_ok(*parts: str):
    print("OK|" + "|".join(parts))


def _out_err(msg: str):
    print("ERR|" + str(msg))


def _cargar_frame(ruta_imagen: str):
    frame = cv2.imread(ruta_imagen)
    if frame is None:
        raise ValueError(f"No se pudo leer la imagen: {ruta_imagen}")
    return frame


def cmd_list_users():
    usuarios = bd.obtener_todos_usuarios()
    for u in usuarios:
        print(f"{u['id']}|{u['usuario']}|{u['nombre']}|{u['apellido']}")


def cmd_register(nombre: str, apellido: str, usuario: str, contrasena: str, ruta: str):
    if bd.usuario_existe(usuario):
        _out_err(f"El usuario {usuario} ya existe")
        return

    frame = _cargar_frame(ruta)
    encoding, _ = obtener_encoding_desde_frame(frame)
    if encoding is None:
        _out_err("No se detecto rostro en la foto")
        return

    bd.registrar_usuario(nombre, apellido, usuario, contrasena, encoding)
    _out_ok("Usuario registrado", usuario)


def cmd_verify_manual(usuario: str, contrasena: str):
    user = bd.verificar_credenciales(usuario, contrasena)
    if not user:
        _out_err("Credenciales incorrectas")
        return
    nombre = f"{user['nombre']} {user['apellido']}"
    _out_ok("Credenciales correctas", nombre, user["usuario"])


def cmd_identify_face(ruta: str, id_objetivo: str):
    frame = _cargar_frame(ruta)
    encoding, _ = obtener_encoding_desde_frame(frame)
    if encoding is None:
        _out_err("No se detecto rostro")
        return

    usuarios = bd.obtener_todos_usuarios()
    detectado = identificar_rostro(encoding, usuarios)

    if not detectado:
        _out_ok("acceso_denegado", "Desconocido", "desconocido", "sin_id")
        return

    nombre_detectado = f"{detectado['nombre']} {detectado['apellido']}"
    usuario_detectado = detectado["usuario"]
    id_detectado = detectado["id"]

    if id_detectado == id_objetivo:
        _out_ok("acceso_correcto", nombre_detectado, usuario_detectado, id_detectado)
    else:
        _out_ok("acceso_denegado", nombre_detectado, usuario_detectado, id_detectado)


def main():
    try:
        if len(sys.argv) < 2:
            _out_err("Falta comando")
            return

        cmd = sys.argv[1]

        if cmd == "list_users":
            cmd_list_users()
        elif cmd == "register":
            if len(sys.argv) != 7:
                _out_err("Uso: register <nombre> <apellido> <usuario> <contrasena> <ruta_imagen>")
                return
            cmd_register(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6])
        elif cmd == "verify_manual":
            if len(sys.argv) != 4:
                _out_err("Uso: verify_manual <usuario> <contrasena>")
                return
            cmd_verify_manual(sys.argv[2], sys.argv[3])
        elif cmd == "identify_face":
            if len(sys.argv) != 4:
                _out_err("Uso: identify_face <ruta_imagen> <id_objetivo>")
                return
            cmd_identify_face(sys.argv[2], sys.argv[3])
        else:
            _out_err(f"Comando no soportado: {cmd}")
    except Exception as ex:
        _out_err(str(ex))


if __name__ == "__main__":
    main()
