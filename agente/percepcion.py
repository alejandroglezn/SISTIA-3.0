"""
SISTIA 3.0

Módulo de percepción textual y visual.

Conserva las funciones originales del agente inteligente
y utiliza los modelos previamente entrenados.
"""

import os
import numpy as np
import tensorflow as tf

from threading import Lock

from .modelos import cargar_modelos
from .configuracion import cargar_configuraciones


# Componentes de percepción

vectorizador = None

modelo_svm = None

modelo_sistia = None

categorias_visuales = None


# Control de inicialización

_percepcion_inicializada = False

_bloqueo_inicializacion = Lock()


def inicializar_percepcion():

    """
    Recupera los componentes de inteligencia artificial.

    La inicialización se realiza una sola vez por proceso.
    """

    global vectorizador
    global modelo_svm
    global modelo_sistia
    global categorias_visuales
    global _percepcion_inicializada


    with _bloqueo_inicializacion:

        if not _percepcion_inicializada:

            componentes = cargar_modelos()

            configuraciones = cargar_configuraciones()


            categorias = list(

                configuraciones["categorias"][
                    "categorias_visuales"
                ]

            )


            if categorias != componentes["validacion"][
                "categorias_visuales"
            ]:

                raise ValueError(
                    "Las categorías visuales no coinciden."
                )


            vectorizador = componentes["vectorizador"]

            modelo_svm = componentes["modelo_svm"]

            modelo_sistia = componentes["modelo_sistia"]

            categorias_visuales = categorias

            _percepcion_inicializada = True


    return obtener_estado_percepcion()


def obtener_estado_percepcion():

    """Consulta la disponibilidad de los componentes."""

    return {

        "inicializada": _percepcion_inicializada,

        "vectorizador_disponible":
            vectorizador is not None,

        "modelo_textual_disponible":
            modelo_svm is not None,

        "modelo_visual_disponible":
            modelo_sistia is not None,

        "categorias_visuales":

            list(categorias_visuales)

            if categorias_visuales is not None

            else []

    }


def percibir_texto(mensaje=None):

    # Estructura inicial del resultado

    resultado = {
        "mensaje_usuario": mensaje,
        "intencion": None,
        "error_textual": False,
        "error": None
    }

    # Verificar si se proporcionó un mensaje

    if mensaje is None:

        return resultado

    # Validar el tipo de dato

    if not isinstance(mensaje, str):

        resultado.update({
            "error_textual": True,
            "error": "El mensaje debe ser una cadena de texto."
        })

        return resultado

    # Eliminar espacios innecesarios

    mensaje = mensaje.strip()

    resultado["mensaje_usuario"] = mensaje

    # Verificar si el mensaje está vacío

    if not mensaje:

        return resultado

    # Procesar y clasificar el mensaje

    try:

        texto_vectorizado = vectorizador.transform(
            [mensaje]
        )

        # Verificar si existen características reconocidas

        if texto_vectorizado.nnz == 0:

            resultado.update({
                "error_textual": True,
                "error": "No se identificaron términos reconocidos."
            })

            return resultado

        # Identificar la intención

        intencion = modelo_svm.predict(
            texto_vectorizado
        )[0]

        resultado["intencion"] = str(intencion)

    except Exception as error:

        resultado.update({
            "error_textual": True,
            "error": str(error)
        })

    return resultado


def percibir_imagen(ruta_imagen=None):

    # Estructura inicial del resultado

    resultado = {
        "categoria_imagen": None,
        "confianza_visual": None,
        "error_visual": False,
        "error": None
    }

    # Verificar si se proporcionó una imagen

    if ruta_imagen is None:

        return resultado

    # Validar el tipo de dato

    if not isinstance(ruta_imagen, str):

        resultado.update({
            "error_visual": True,
            "error": "La ruta de la imagen debe ser texto."
        })

        return resultado

    # Eliminar espacios innecesarios

    ruta_imagen = ruta_imagen.strip()

    if not ruta_imagen:

        return resultado

    # Verificar la existencia del archivo

    if not os.path.isfile(ruta_imagen):

        resultado.update({
            "error_visual": True,
            "error": "No se encontró el archivo de imagen."
        })

        return resultado

    # Procesar y clasificar la imagen

    try:

        imagen = tf.keras.utils.load_img(
            ruta_imagen,
            target_size=(224, 224),
            color_mode="rgb"
        )

        imagen_array = tf.keras.utils.img_to_array(
            imagen
        )

        imagen_array = np.expand_dims(
            imagen_array,
            axis=0
        )

        # Realizar la predicción

        predicciones = modelo_sistia.predict(
            imagen_array,
            verbose=0
        )

        probabilidades = predicciones[0]

        # Validar las predicciones

        if (
            probabilidades.shape != (len(categorias_visuales),)
            or not np.all(np.isfinite(probabilidades))
            or np.any(probabilidades < 0)
            or np.any(probabilidades > 1)
            or not np.isclose(np.sum(probabilidades), 1.0)
        ):

            raise ValueError(
                "El modelo generó predicciones inválidas."
            )

        # Identificar la categoría visual

        indice = int(np.argmax(probabilidades))

        categoria_imagen = categorias_visuales[indice]

        # Calcular la confianza visual

        confianza = float(
            np.max(probabilidades) * 100
        )

        # Actualizar el resultado

        resultado.update({
            "categoria_imagen": categoria_imagen,
            "confianza_visual": confianza
        })

    except Exception as error:

        resultado.update({
            "error_visual": True,
            "error": str(error)
        })

    return resultado


def percibir_entrada(mensaje=None, ruta_imagen=None):

    # Ejecutar la percepción textual

    resultado_textual = percibir_texto(mensaje)

    # Ejecutar la percepción visual

    resultado_visual = percibir_imagen(ruta_imagen)

    # Registrar los errores identificados

    errores = []

    if resultado_textual["error_textual"]:

        errores.append({
            "componente": "textual",
            "mensaje": resultado_textual["error"]
        })

    if resultado_visual["error_visual"]:

        errores.append({
            "componente": "visual",
            "mensaje": resultado_visual["error"]
        })

    # Integrar los resultados de percepción

    resultado = {
        "mensaje_usuario": resultado_textual["mensaje_usuario"],
        "intencion": resultado_textual["intencion"],
        "categoria_imagen": resultado_visual["categoria_imagen"],
        "confianza_visual": resultado_visual["confianza_visual"],
        "error_textual": resultado_textual["error_textual"],
        "error_visual": resultado_visual["error_visual"],
        "errores": errores
    }

    return resultado
