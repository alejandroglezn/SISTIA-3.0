
"""
SISTIA 3.0
API REST del agente inteligente de soporte técnico.
"""

import os
import tempfile

from uuid import uuid4
from pathlib import Path
from copy import deepcopy
from threading import RLock

from flask import Flask, request, jsonify
from werkzeug.exceptions import RequestEntityTooLarge
from PIL import Image

from agente.estados import crear_estado_agente

from agente.agente_principal import (
    procesar_interaccion_agente
)

from agente.percepcion import (
    inicializar_percepcion,
    obtener_estado_percepcion
)


# ============================================================
# CONFIGURACIÓN DE LA APLICACIÓN
# ============================================================

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

sesiones = {}

bloqueo_sesiones = RLock()

formatos_imagen = {
    "JPEG": ".jpg",
    "PNG": ".png",
    "WEBP": ".webp"
}


# ============================================================
# INICIALIZACIÓN DE MODELOS
# ============================================================

estado_percepcion = inicializar_percepcion()

if not estado_percepcion["inicializada"]:

    raise RuntimeError(
        "No fue posible inicializar SISTIA 3.0."
    )


# ============================================================
# RESPUESTAS DE ERROR
# ============================================================

def respuesta_error(mensaje, codigo=400):

    return jsonify({

        "exito": False,
        "error": mensaje

    }), codigo


@app.errorhandler(413)
def archivo_demasiado_grande(error):

    return respuesta_error(
        "La solicitud supera el límite de 10 MB.",
        413
    )


# ============================================================
# ENDPOINT 1 - ESTADO DEL SERVICIO
# ============================================================

@app.route("/health", methods=["GET"])
def health():

    estado = obtener_estado_percepcion()

    with bloqueo_sesiones:

        cantidad_sesiones = len(sesiones)

    return jsonify({

        "exito": True,
        "servicio": "SISTIA",
        "version": "3.0",
        "estado": "disponible",
        "modelos_inicializados": estado["inicializada"],
        "sesiones_activas": cantidad_sesiones

    }), 200


# ============================================================
# ENDPOINT 2 - CREAR SESIÓN
# ============================================================

@app.route("/sesion", methods=["POST"])
def crear_sesion():

    id_sesion = str(uuid4())

    estado = crear_estado_agente()

    with bloqueo_sesiones:

        sesiones[id_sesion] = estado

    return jsonify({

        "exito": True,
        "id_sesion": id_sesion,
        "mensaje": (
            "Bienvenido a SISTIA 3.0. "
            "Describe la incidencia tecnológica que presentas."
        ),
        "estado": deepcopy(estado)

    }), 201


# ============================================================
# ENDPOINT 3 - CONSULTAR SESIÓN
# ============================================================

@app.route("/sesion/<id_sesion>", methods=["GET"])
def consultar_sesion(id_sesion):

    with bloqueo_sesiones:

        if id_sesion not in sesiones:

            return respuesta_error(
                "La sesión no existe.",
                404
            )

        estado = deepcopy(sesiones[id_sesion])

    return jsonify({

        "exito": True,
        "id_sesion": id_sesion,
        "estado": estado

    }), 200


# ============================================================
# ENDPOINT 4 - ELIMINAR SESIÓN
# ============================================================

@app.route("/sesion/<id_sesion>", methods=["DELETE"])
def eliminar_sesion(id_sesion):

    with bloqueo_sesiones:

        if id_sesion not in sesiones:

            return respuesta_error(
                "La sesión no existe.",
                404
            )

        del sesiones[id_sesion]

    return jsonify({

        "exito": True,
        "mensaje": "Sesión eliminada correctamente."

    }), 200


# ============================================================
# ENDPOINT 5 - INTERACCIÓN CON EL AGENTE
# ============================================================

@app.route("/chat", methods=["POST"])
def chat():

    ruta_imagen = None
    imagen = None

    try:

        if request.is_json:

            datos = request.get_json(silent=True)

            if not isinstance(datos, dict):

                return respuesta_error(
                    "El contenido JSON no es válido."
                )

        elif request.mimetype == "multipart/form-data":

            datos = request.form.to_dict()

            imagen = request.files.get("imagen")

        else:

            return respuesta_error(
                "Formato de solicitud no admitido.",
                415
            )

        id_sesion = datos.get("id_sesion")
        mensaje = datos.get("mensaje")
        respuesta = datos.get("respuesta")

        if not isinstance(id_sesion, str) or not id_sesion:

            return respuesta_error(
                "Se requiere un identificador de sesión."
            )

        for valor in (mensaje, respuesta):

            if valor is not None and not isinstance(valor, str):

                return respuesta_error(
                    "El mensaje y la respuesta deben ser texto."
                )

        # Validar y guardar temporalmente la imagen.

        if imagen is not None:

            try:

                with Image.open(imagen.stream) as archivo:

                    formato = archivo.format

                    archivo.verify()

                if formato not in formatos_imagen:

                    return respuesta_error(
                        "Formato de imagen no admitido."
                    )

                imagen.stream.seek(0)

                with tempfile.NamedTemporaryFile(

                    suffix=formatos_imagen[formato],
                    delete=False

                ) as temporal:

                    ruta_imagen = temporal.name

                    imagen.save(temporal)

            except Exception:

                return respuesta_error(
                    "La imagen proporcionada no es válida."
                )

        # Procesar la interacción.

        with bloqueo_sesiones:

            if id_sesion not in sesiones:

                return respuesta_error(
                    "La sesión no existe.",
                    404
                )

            estado = sesiones[id_sesion]

            resultado = procesar_interaccion_agente(

                estado,
                mensaje=mensaje,
                ruta_imagen=ruta_imagen,
                respuesta=respuesta

            )

            estado_actual = deepcopy(estado)

        return jsonify({

            "exito": resultado["exito"],
            "id_sesion": id_sesion,
            "resultado": resultado,
            "estado": estado_actual

        }), 200

    except RequestEntityTooLarge:

        return respuesta_error(
            "La solicitud supera el límite de 10 MB.",
            413
        )

    except Exception:

        app.logger.exception(
            "Error durante la interacción con SISTIA."
        )

        return respuesta_error(
            "Ocurrió un error interno en SISTIA.",
            500
        )

    finally:

        if ruta_imagen and os.path.isfile(ruta_imagen):

            os.remove(ruta_imagen)


# ============================================================
# EJECUCIÓN DEL SERVIDOR
# ============================================================

if __name__ == "__main__":

    app.run(

        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False

    )
