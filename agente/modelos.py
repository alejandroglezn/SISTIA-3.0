"""
SISTIA 3.0

Módulo de recuperación de modelos de inteligencia artificial.

Recupera los componentes previamente entrenados sin realizar
modificaciones ni nuevos entrenamientos.
"""

from pathlib import Path

import joblib
import tensorflow as tf

from .preprocesamiento import preprocesar_texto
from .configuracion import cargar_configuraciones


RUTA_PROYECTO = Path(__file__).resolve().parent.parent

RUTA_MODELOS = RUTA_PROYECTO / "modelos"


def obtener_rutas_modelos():

    """Devuelve las rutas de los componentes persistentes."""

    return {

        "vectorizador":
            RUTA_MODELOS / "vectorizador.joblib",

        "modelo_textual":
            RUTA_MODELOS / "modelo_textual.joblib",

        "modelo_visual":
            RUTA_MODELOS / "modelo_visual.keras"

    }


def verificar_archivos_modelos():

    """Comprueba la disponibilidad de los archivos."""

    rutas = obtener_rutas_modelos()

    for nombre, ruta in rutas.items():

        if not ruta.is_file():

            raise FileNotFoundError(
                f"Componente no disponible: {nombre}. "
                f"Ruta: {ruta}"
            )

        if ruta.stat().st_size == 0:

            raise ValueError(
                f"Archivo vacío: {ruta}"
            )

    return rutas


def validar_componentes_modelos(
    vectorizador,
    modelo_svm,
    modelo_sistia,
    configuraciones
):

    """Valida la compatibilidad de los modelos recuperados."""

    categorias = configuraciones["categorias"]

    categorias_textuales = list(
        categorias["categorias_textuales"]
    )

    categorias_visuales = list(
        categorias["categorias_visuales"]
    )


    # Validar preprocesador independiente

    if vectorizador.preprocessor is not preprocesar_texto:

        raise ValueError(
            "El vectorizador no utiliza el "
            "preprocesador independiente esperado."
        )


    # Validar características textuales

    caracteristicas = len(
        vectorizador.get_feature_names_out()
    )

    if caracteristicas != modelo_svm.n_features_in_:

        raise ValueError(
            "Las características del vectorizador "
            "no coinciden con el modelo textual."
        )


    # Validar categorías textuales

    if list(modelo_svm.classes_) != categorias_textuales:

        raise ValueError(
            "Las categorías textuales no coinciden."
        )


    # Validar dimensiones visuales

    if tuple(modelo_sistia.input_shape[1:]) != (224, 224, 3):

        raise ValueError(
            "Las dimensiones de entrada visual no coinciden."
        )


    if modelo_sistia.output_shape[-1] != len(categorias_visuales):

        raise ValueError(
            "La cantidad de categorías visuales no coincide."
        )


    return {

        "preprocesador_validado": True,

        "caracteristicas_textuales": caracteristicas,

        "categorias_textuales": categorias_textuales,

        "categorias_visuales": categorias_visuales,

        "entrada_visual": tuple(
            modelo_sistia.input_shape[1:]
        ),

        "salidas_visuales": int(
            modelo_sistia.output_shape[-1]
        ),

        "parametros_modelo_visual": int(
            modelo_sistia.count_params()
        ),

        "componentes_compatibles": True

    }


def cargar_modelos():

    """Recupera y valida los tres componentes persistentes."""

    rutas = verificar_archivos_modelos()

    configuraciones = cargar_configuraciones()


    vectorizador = joblib.load(
        rutas["vectorizador"]
    )

    modelo_svm = joblib.load(
        rutas["modelo_textual"]
    )

    modelo_sistia = tf.keras.models.load_model(

        rutas["modelo_visual"],

        compile=False,

        safe_mode=True

    )


    validacion = validar_componentes_modelos(

        vectorizador,

        modelo_svm,

        modelo_sistia,

        configuraciones

    )


    return {

        "vectorizador": vectorizador,

        "modelo_svm": modelo_svm,

        "modelo_sistia": modelo_sistia,

        "validacion": validacion

    }
