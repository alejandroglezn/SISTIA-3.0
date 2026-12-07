"""
SISTIA 3.0 - Módulo de toma de decisiones.

Evalúa la compatibilidad multimodal, la confianza
visual y las reglas de decisión del agente inteligente.
"""

import math
import numpy as np

from numbers import Real
from copy import deepcopy

from .configuracion import cargar_configuraciones


_configuraciones = cargar_configuraciones()


matriz_compatibilidad = (
    _configuraciones["matriz_compatibilidad"]
)


diagnosticos_multimodales = (
    _configuraciones["diagnosticos_multimodales"]
)


diagnosticos_visuales_aclaracion = (
    _configuraciones["diagnosticos_visuales_aclaracion"]
)


categorias_visuales = (
    _configuraciones["categorias"]["categorias_visuales"]
)


UMBRAL_CONFIANZA_MEDIA = (
    _configuraciones["parametros"]["UMBRAL_CONFIANZA_MEDIA"]
)


UMBRAL_CONFIANZA_ALTA = (
    _configuraciones["parametros"]["UMBRAL_CONFIANZA_ALTA"]
)


def consultar_compatibilidad(intencion, categoria_imagen):

    # Verificar disponibilidad de las predicciones

    if intencion is None or categoria_imagen is None:
        return "informacion_insuficiente"

    # Verificar que exista la intención textual

    if intencion not in matriz_compatibilidad:
        return "categoria_desconocida"

    # Verificar que exista la categoría visual

    if categoria_imagen not in matriz_compatibilidad[intencion]:
        return "categoria_desconocida"

    # Consultar la matriz de compatibilidad

    return matriz_compatibilidad[intencion][categoria_imagen]


def evaluar_confianza_visual(confianza):

    # Verificar disponibilidad

    if confianza is None:
        return "no_disponible"

    # Validar el tipo de dato

    if isinstance(confianza, bool) or not isinstance(confianza, Real):
        return "invalida"

    # Validar que el valor sea finito

    if not math.isfinite(confianza):
        return "invalida"

    # Validar el rango permitido

    if confianza < 0 or confianza > 100:
        return "invalida"

    # Determinar el nivel de confianza

    if confianza >= UMBRAL_CONFIANZA_ALTA:
        return "alta"

    elif confianza >= UMBRAL_CONFIANZA_MEDIA:
        return "media"

    else:
        return "baja"


def tomar_decision_multimodal(
    intencion=None,
    categoria_imagen=None,
    confianza_visual=None,
    error_visual=False
):

    # Evaluar la información recibida

    nivel_confianza = evaluar_confianza_visual(
        confianza_visual
    )

    compatibilidad = consultar_compatibilidad(
        intencion,
        categoria_imagen
    )

    # Estructura inicial de la decisión

    decision = {
        "regla": None,
        "accion": None,
        "compatibilidad": compatibilidad,
        "nivel_confianza": nivel_confianza,
        "diagnostico": None,
        "mensaje": None
    }

    # Validar la intención textual

    if intencion is not None and intencion not in matriz_compatibilidad:

        decision.update({
            "regla": "R01",
            "accion": "solicitar_informacion",
            "mensaje": (
                "No he identificado una categoría de soporte "
                "válida. Describe nuevamente la incidencia."
            )
        })

    # R08: Error durante la clasificación visual

    elif (
        error_visual
        or nivel_confianza == "invalida"
        or (
            categoria_imagen is not None
            and categoria_imagen not in
            matriz_compatibilidad["impresoras"]
        )
        or (
            categoria_imagen is not None
            and confianza_visual is None
        )
        or (
            categoria_imagen is None
            and confianza_visual is not None
        )
    ):

        if intencion is not None:

            decision.update({
                "regla": "R08",
                "accion": "iniciar_diagnostico",
                "diagnostico": intencion,
                "mensaje": (
                    "No fue posible interpretar correctamente "
                    "la imagen. Continuaremos mediante "
                    "la descripción de la incidencia."
                )
            })

        else:

            decision.update({
                "regla": "R08",
                "accion": "solicitar_informacion",
                "mensaje": (
                    "No fue posible interpretar la imagen. "
                    "Describe el problema o adjunta otra fotografía."
                )
            })

    # R01: Sin información disponible

    elif intencion is None and categoria_imagen is None:

        decision.update({
            "regla": "R01",
            "accion": "solicitar_informacion",
            "mensaje": (
                "Describe el problema técnico que presentas."
            )
        })

    # R02: Solamente información textual

    elif categoria_imagen is None:

        decision.update({
            "regla": "R02",
            "accion": "iniciar_diagnostico",
            "diagnostico": intencion,
            "mensaje": (
                "Continuaremos con el diagnóstico "
                "de la incidencia reportada."
            )
        })

    # R03: Solamente información visual

    elif intencion is None:

        decision.update({
            "regla": "R03",
            "accion": "solicitar_informacion",
            "mensaje": (
                "He recibido una fotografía. "
                "Describe el problema que presenta el equipo."
            )
        })

    # R04: Confianza visual limitada

    elif nivel_confianza in ["baja", "media"]:

        decision.update({
            "regla": "R04",
            "accion": "solicitar_confirmacion",
            "mensaje": (
                "La identificación visual tiene una confianza "
                "limitada. Confirma qué equipo o problema "
                "aparece en la fotografía."
            )
        })

    # R05: Predicciones compatibles

    elif compatibilidad == "compatible":

        diagnostico = diagnosticos_multimodales.get(
            (intencion, categoria_imagen),
            intencion
        )

        decision.update({
            "regla": "R05",
            "accion": "iniciar_diagnostico",
            "diagnostico": diagnostico,
            "mensaje": (
                "La descripción y la fotografía presentan "
                "información compatible. Iniciaremos "
                "el procedimiento de diagnóstico correspondiente."
            )
        })

    # R06: Compatibilidad indeterminada

    elif compatibilidad == "indeterminada":

        decision.update({
            "regla": "R06",
            "accion": "solicitar_informacion",
            "mensaje": (
                "La fotografía no permite precisar la incidencia. "
                "Proporciona más detalles sobre el problema."
            )
        })

    # R07: Predicciones contradictorias

    elif compatibilidad == "contradictoria":

        decision.update({
            "regla": "R07",
            "accion": "aclarar_contradiccion",
            "mensaje": (
                "La descripción y la fotografía parecen "
                "corresponder a problemas diferentes. "
                "Confirma cuál es la incidencia que deseas atender."
            )
        })

    # Devolver la decisión estructurada

    return decision
