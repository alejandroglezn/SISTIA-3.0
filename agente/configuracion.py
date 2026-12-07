
"""
SISTIA 3.0
Recuperación de configuraciones del agente inteligente.
"""

import json

from pathlib import Path


RUTA_PROYECTO = Path(__file__).resolve().parents[1]

RUTA_CONFIGURACION = RUTA_PROYECTO / "configuracion"


def cargar_json(nombre_archivo, ruta_configuracion=None):

    directorio = (
        Path(ruta_configuracion)
        if ruta_configuracion is not None
        else RUTA_CONFIGURACION
    )

    ruta = directorio / nombre_archivo

    with ruta.open(encoding="utf-8") as archivo:

        return json.load(archivo)


def cargar_configuraciones(ruta_configuracion=None):

    categorias = cargar_json(
        "categorias.json",
        ruta_configuracion
    )

    compatibilidad = cargar_json(
        "compatibilidad.json",
        ruta_configuracion
    )

    procedimientos = cargar_json(
        "procedimientos.json",
        ruta_configuracion
    )

    estados = cargar_json(
        "estados.json",
        ruta_configuracion
    )

    integracion = cargar_json(
        "integracion_conversacional.json",
        ruta_configuracion
    )

    parametros = cargar_json(
        "parametros.json",
        ruta_configuracion
    )

    # Recuperar claves de tipo tupla

    diagnosticos_multimodales = {

        (
            registro["intencion"],
            registro["categoria_visual"]
        ): registro["diagnostico"]

        for registro in (
            compatibilidad["diagnosticos_multimodales"]
        )

    }

    # Recuperar conjuntos de la función principal

    campos_conjunto = [

        "estados",
        "estados_terminales",
        "estados_espera",
        "campos_estado",
        "campos_respuesta"

    ]

    for campo in campos_conjunto:

        estados[campo] = set(estados[campo])

    estados["matriz_transiciones"] = {

        origen: set(destinos)

        for origen, destinos in (
            estados["matriz_transiciones"].items()
        )

    }

    # Recuperar conjuntos de integración conversacional

    campos_integracion = [

        "campos_estado_integracion_espera",
        "estados_espera_integracion",
        "campos_respuesta_integracion_espera"

    ]

    for campo in campos_integracion:

        integracion[campo] = set(integracion[campo])

    return {

        "categorias": categorias,

        "matriz_compatibilidad":
            compatibilidad["matriz_compatibilidad"],

        "diagnosticos_multimodales":
            diagnosticos_multimodales,

        "diagnosticos_visuales_aclaracion":
            compatibilidad["diagnosticos_visuales_aclaracion"],

        "procedimientos": procedimientos,

        "estados": estados,

        "integracion": integracion,

        "parametros": parametros

    }
