"""
reconocimiento.py  -  Utilidades de reconocimiento facial

Funciones auxiliares que usan la libreria face_recognition
para extraer encodings y comparar rostros.
"""

import json
import numpy as np
import cv2
import face_recognition


def obtener_encoding_desde_frame(frame_bgr):
    """
    Dado un frame BGR de OpenCV, detecta el primer rostro y retorna
    su encoding vectorial junto con las ubicaciones de todos los rostros.

    Retorna:
        (encoding_numpy, [(top, right, bottom, left), ...])
        o (None, []) si no se detecta ningun rostro.
    """
    # Reducir al 50% para que el procesamiento sea mas rapido
    pequeno = cv2.resize(frame_bgr, (0, 0), fx=0.5, fy=0.5)
    rgb = cv2.cvtColor(pequeno, cv2.COLOR_BGR2RGB)

    locs = face_recognition.face_locations(rgb)
    if not locs:
        return None, []

    encodings = face_recognition.face_encodings(rgb, locs)
    if not encodings:
        return None, []

    # Escalar ubicaciones al tamano original (x2)
    locs_orig = [(t * 2, r * 2, b * 2, l * 2) for t, r, b, l in locs]
    return encodings[0], locs_orig


def identificar_rostro(encoding_desconocido, usuarios: list,
                       tolerancia: float = 0.50):
    """
    Busca en la lista de usuarios al que mejor coincida con el encoding dado.

    Parametros:
        encoding_desconocido : numpy array de 128 dimensiones.
        usuarios             : lista de dicts con campo 'face_encoding' (JSON).
        tolerancia           : distancia maxima aceptada (menor = mas estricto).

    Retorna:
        Dict del usuario encontrado, o None si nadie supera el umbral.
    """
    if encoding_desconocido is None or not usuarios:
        return None

    mejor_usuario = None
    mejor_distancia = tolerancia  # solo acepta si distancia < tolerancia

    for u in usuarios:
        try:
            enc_guardado = np.array(json.loads(u["face_encoding"]))
        except (json.JSONDecodeError, KeyError, TypeError, ValueError):
            continue

        distancia = face_recognition.face_distance(
            [enc_guardado], encoding_desconocido
        )[0]

        if distancia < mejor_distancia:
            mejor_distancia = distancia
            mejor_usuario = u

    return mejor_usuario
