"""
SISTIA 3.0 - Módulo de diagnóstico técnico.

Responsable de recuperar procedimientos y preguntas,
iniciar diagnósticos, validar respuestas, registrar
verificaciones y procesar transiciones del agente.

Las funciones operativas conservan su implementación
original. El catálogo se recupera desde la configuración
persistida y conserva el orden original de procedimientos.
"""

from copy import deepcopy

from .configuracion import cargar_configuraciones


ORDEN_PROCEDIMIENTOS = (

    "impresoras",
    "atasco_papel",
    "computadoras",
    "monitor_sin_senal",
    "error_computadora",
    "internet",
    "sistemas",
    "correo",
    "error_sistemas",
    "error_correo"

)


_catalogo_recuperado = cargar_configuraciones()["procedimientos"]


if set(_catalogo_recuperado) != set(ORDEN_PROCEDIMIENTOS):

    raise ValueError(
        "El catálogo recuperado no contiene los procedimientos esperados."
    )


catalogo_procedimientos = {

    nombre: _catalogo_recuperado[nombre]

    for nombre in ORDEN_PROCEDIMIENTOS

}


del _catalogo_recuperado


def obtener_procedimiento(diagnostico):

    if not isinstance(diagnostico, str):
        return None

    procedimiento = catalogo_procedimientos.get(diagnostico)

    if procedimiento is None:
        return None

    return deepcopy(procedimiento)


def obtener_pregunta(diagnostico, id_pregunta):

    procedimiento = obtener_procedimiento(diagnostico)

    if procedimiento is None:
        return None

    if not isinstance(id_pregunta, str):
        return None

    return procedimiento["preguntas"].get(id_pregunta)


def obtener_pregunta_inicial(diagnostico):

    procedimiento = obtener_procedimiento(diagnostico)

    if procedimiento is None:
        return None

    id_pregunta = procedimiento["pregunta_inicial"]

    pregunta = obtener_pregunta(
        diagnostico,
        id_pregunta
    )

    if pregunta is None:
        return None

    return {
        "id_pregunta": id_pregunta,
        "pregunta": pregunta["pregunta"],
        "tipo": pregunta["tipo"],
        "opciones": pregunta["opciones"]
    }


def iniciar_diagnostico_agente(estado, diagnostico):

    # 1. Recuperar el procedimiento

    procedimiento = obtener_procedimiento(diagnostico)

    # 2. Validar la existencia del procedimiento

    if procedimiento is None:

        return {
            "exito": False,
            "accion": "solicitar_informacion",
            "diagnostico": diagnostico,
            "mensaje": (
                "No se encontró un procedimiento "
                "para el diagnóstico seleccionado."
            ),
            "pregunta": None
        }

    # 3. Recuperar la pregunta inicial

    pregunta_inicial = obtener_pregunta_inicial(
        diagnostico
    )

    if pregunta_inicial is None:

        return {
            "exito": False,
            "accion": "solicitar_informacion",
            "diagnostico": diagnostico,
            "mensaje": (
                "No fue posible recuperar la pregunta "
                "inicial del procedimiento."
            ),
            "pregunta": None
        }

    # 4. Actualizar el estado interno

    estado["diagnostico"] = diagnostico

    estado["pregunta_actual"] = (
        pregunta_inicial["id_pregunta"]
    )

    estado["estado_conversacion"] = "en_diagnostico"

    estado["solucionado"] = False

    estado["requiere_soporte"] = False

    # 5. Generar la respuesta del agente

    respuesta = {

        "exito": True,

        "accion": "iniciar_diagnostico",

        "diagnostico": diagnostico,

        "nombre_procedimiento": procedimiento["nombre"],

        "mensaje": (
            f"Iniciaremos el procedimiento: "
            f"{procedimiento['nombre']}."
        ),

        "pregunta": pregunta_inicial
    }

    # 6. Devolver la respuesta estructurada

    return respuesta


def validar_respuesta_colaborador(estado, respuesta):

    # 1. Recuperar información del estado interno

    diagnostico = estado["diagnostico"]
    id_pregunta = estado["pregunta_actual"]

    # 2. Crear estructura del resultado

    resultado = {
        "valida": False,
        "diagnostico": diagnostico,
        "id_pregunta": id_pregunta,
        "tipo": None,
        "respuesta": None,
        "descripcion": None,
        "transicion": None,
        "mensaje": None
    }

    # 3. Verificar que exista un diagnóstico activo

    if estado["estado_conversacion"] != "en_diagnostico":

        resultado["mensaje"] = (
            "No existe un diagnóstico activo."
        )

        return resultado

    # 4. Recuperar la pregunta pendiente

    pregunta = obtener_pregunta(
        diagnostico,
        id_pregunta
    )

    if pregunta is None:

        resultado["mensaje"] = (
            "No fue posible recuperar la pregunta pendiente."
        )

        return resultado

    resultado["tipo"] = pregunta["tipo"]

    # 5. Validar el tipo de respuesta recibida

    if not isinstance(respuesta, str):

        resultado["mensaje"] = (
            "La respuesta debe proporcionarse como texto."
        )

        return resultado

    # 6. Eliminar espacios innecesarios

    respuesta = respuesta.strip()

    # 7. Validar respuestas vacías

    if not respuesta:

        resultado["mensaje"] = (
            "Por favor, proporciona una respuesta."
        )

        return resultado

    # 8. Validar preguntas de opciones

    if pregunta["tipo"] == "opciones":

        if respuesta not in pregunta["opciones"]:

            resultado["mensaje"] = (
                "Selecciona una de las opciones disponibles."
            )

            return resultado

        resultado.update({

            "valida": True,

            "respuesta": respuesta,

            "descripcion": pregunta["opciones"][respuesta],

            "transicion": pregunta["transiciones"][respuesta],

            "mensaje": "Respuesta válida."
        })

    # 9. Validar preguntas de texto libre

    elif pregunta["tipo"] == "texto":

        resultado.update({

            "valida": True,

            "respuesta": respuesta,

            "descripcion": respuesta,

            "transicion": pregunta["transiciones"]["*"],

            "mensaje": "Respuesta de texto registrada correctamente."
        })

    # 10. Manejar tipos de pregunta desconocidos

    else:

        resultado["mensaje"] = (
            "El tipo de pregunta no está contemplado."
        )

    # 11. Devolver el resultado estructurado

    return resultado


def registrar_verificacion_agente(
    estado,
    resultado_validacion
):

    # 1. Crear estructura del resultado

    resultado = {
        "exito": False,
        "diagnostico": None,
        "id_pregunta": None,
        "verificacion": None,
        "mensaje": None
    }

    # 2. Verificar que la validación sea un diccionario

    if not isinstance(resultado_validacion, dict):

        resultado["mensaje"] = (
            "El resultado de validación no es válido."
        )

        return resultado

    # 3. Comprobar que la respuesta sea válida

    if resultado_validacion.get("valida") is not True:

        resultado["mensaje"] = (
            "No se puede registrar una respuesta inválida."
        )

        return resultado

    # 4. Recuperar los identificadores

    diagnostico = resultado_validacion.get("diagnostico")

    id_pregunta = resultado_validacion.get("id_pregunta")

    resultado["diagnostico"] = diagnostico

    resultado["id_pregunta"] = id_pregunta

    # 5. Verificar que exista un diagnóstico activo

    if estado["estado_conversacion"] != "en_diagnostico":

        resultado["mensaje"] = (
            "No existe un diagnóstico activo."
        )

        return resultado

    # 6. Verificar la correspondencia con el estado interno

    if (
        diagnostico != estado["diagnostico"]
        or id_pregunta != estado["pregunta_actual"]
    ):

        resultado["mensaje"] = (
            "La respuesta no corresponde a la pregunta actual."
        )

        return resultado

    # 7. Recuperar la pregunta del catálogo

    pregunta = obtener_pregunta(
        diagnostico,
        id_pregunta
    )

    if pregunta is None:

        resultado["mensaje"] = (
            "No fue posible recuperar la pregunta."
        )

        return resultado

    # 8. Confirmar nuevamente la validez de la respuesta

    validacion_confirmada = validar_respuesta_colaborador(
        estado,
        resultado_validacion.get("respuesta")
    )

    if validacion_confirmada["valida"] is not True:

        resultado["mensaje"] = (
            "No fue posible confirmar la respuesta."
        )

        return resultado

    # 9. Construir el registro de verificación

    verificacion = {
        "respuesta": validacion_confirmada["respuesta"],
        "descripcion": validacion_confirmada["descripcion"],
        "tipo": validacion_confirmada["tipo"]
    }

    # 10. Crear el registro del procedimiento
    # si todavía no existe

    if diagnostico not in estado["verificaciones"]:

        estado["verificaciones"][diagnostico] = {}

    # 11. Registrar la verificación

    estado["verificaciones"][diagnostico][id_pregunta] = (
        deepcopy(verificacion)
    )

    # 12. Actualizar el resultado

    resultado.update({

        "exito": True,

        "verificacion": deepcopy(verificacion),

        "mensaje": "Verificación registrada correctamente."
    })

    # 13. Devolver el resultado estructurado

    return resultado


def procesar_transicion_agente(
    estado,
    resultado_validacion
):

    # 1. Crear estructura del resultado

    resultado = {
        "exito": False,
        "accion": None,
        "diagnostico": estado["diagnostico"],
        "pregunta": None,
        "recomendacion": None,
        "solucionado": estado["solucionado"],
        "requiere_soporte": estado["requiere_soporte"],
        "mensaje": None
    }

    # 2. Validar la información recibida

    if not isinstance(resultado_validacion, dict):

        resultado["mensaje"] = (
            "El resultado de validación no es válido."
        )

        return resultado

    if resultado_validacion.get("valida") is not True:

        resultado["mensaje"] = (
            "No se puede procesar una respuesta inválida."
        )

        return resultado

    # 3. Comprobar que exista un diagnóstico activo

    if estado["estado_conversacion"] != "en_diagnostico":

        resultado["mensaje"] = (
            "No existe un diagnóstico activo."
        )

        return resultado

    # 4. Verificar correspondencia con la pregunta actual

    if (
        resultado_validacion.get("diagnostico")
        != estado["diagnostico"]
        or
        resultado_validacion.get("id_pregunta")
        != estado["pregunta_actual"]
    ):

        resultado["mensaje"] = (
            "La respuesta no corresponde a la pregunta actual."
        )

        return resultado

    # 5. Confirmar la respuesta y recuperar la transición

    validacion_confirmada = validar_respuesta_colaborador(
        estado,
        resultado_validacion.get("respuesta")
    )

    if validacion_confirmada["valida"] is not True:

        resultado["mensaje"] = (
            "No fue posible confirmar la respuesta."
        )

        return resultado

    transicion = validacion_confirmada["transicion"]

    if not isinstance(transicion, dict):

        resultado["mensaje"] = (
            "La estructura de la transición no es válida."
        )

        return resultado

    # 6. Recuperar los elementos de la transición

    accion = transicion.get(
        "accion",
        "continuar_diagnostico"
    )

    siguiente = transicion.get("siguiente")

    recomendacion = transicion.get("recomendacion")

    nuevo_diagnostico = transicion.get("diagnostico")

    # 7. Crear una copia temporal del estado

    estado_temporal = deepcopy(estado)

    pregunta_siguiente = None

    # ==================================================
    # 8. CONTINUAR DIAGNÓSTICO
    # ==================================================

    if accion == "continuar_diagnostico":

        pregunta_siguiente = obtener_pregunta(
            estado_temporal["diagnostico"],
            siguiente
        )

        if pregunta_siguiente is None:

            resultado["mensaje"] = (
                "No fue posible recuperar la siguiente pregunta."
            )

            return resultado

        estado_temporal["pregunta_actual"] = siguiente

        estado_temporal["estado_conversacion"] = (
            "en_diagnostico"
        )

    # ==================================================
    # 9. CAMBIAR DE PROCEDIMIENTO
    # ==================================================

    elif accion == "iniciar_diagnostico":

        inicio = iniciar_diagnostico_agente(
            estado_temporal,
            nuevo_diagnostico
        )

        if inicio["exito"] is not True:

            resultado["mensaje"] = (
                "No fue posible iniciar el nuevo procedimiento."
            )

            return resultado

        pregunta_siguiente = inicio["pregunta"]

    # ==================================================
    # 10. FINALIZAR DIAGNÓSTICO
    # ==================================================

    elif accion == "finalizar_diagnostico":

        estado_temporal["pregunta_actual"] = None

        estado_temporal["solucionado"] = True

        estado_temporal["requiere_soporte"] = False

        estado_temporal["estado_conversacion"] = (
            "finalizado"
        )

    # ==================================================
    # 11. ESCALAR INCIDENCIA
    # ==================================================

    elif accion == "escalar_incidencia":

        estado_temporal["pregunta_actual"] = None

        estado_temporal["solucionado"] = False

        estado_temporal["requiere_soporte"] = True

        estado_temporal["estado_conversacion"] = (
            "escalado"
        )

    # ==================================================
    # 12. ACCIÓN DESCONOCIDA
    # ==================================================

    else:

        resultado["mensaje"] = (
            f"La acción '{accion}' no está contemplada."
        )

        return resultado

    # 13. Confirmar los cambios en el estado original

    estado.update(estado_temporal)

    # 14. Construir la respuesta estructurada

    resultado.update({

        "exito": True,

        "accion": accion,

        "diagnostico": estado["diagnostico"],

        "pregunta": deepcopy(pregunta_siguiente),

        "recomendacion": recomendacion,

        "solucionado": estado["solucionado"],

        "requiere_soporte": estado["requiere_soporte"],

        "mensaje": "Transición procesada correctamente."

    })

    # 15. Devolver el resultado

    return resultado


def procesar_respuesta_agente(estado, respuesta):

    # 1. Crear estructura del resultado

    resultado = {
        "exito": False,
        "accion": None,
        "diagnostico": estado["diagnostico"],
        "pregunta": None,
        "recomendacion": None,
        "solucionado": estado["solucionado"],
        "requiere_soporte": estado["requiere_soporte"],
        "mensaje": None
    }

    # 2. Comprobar que exista un diagnóstico activo

    if estado["estado_conversacion"] != "en_diagnostico":

        resultado["mensaje"] = (
            "No existe un diagnóstico activo."
        )

        return resultado

    # 3. Crear una copia temporal del estado

    estado_temporal = deepcopy(estado)

    # 4. Validar la respuesta del colaborador

    validacion = validar_respuesta_colaborador(
        estado_temporal,
        respuesta
    )

    # 5. Gestionar respuestas inválidas

    if validacion["valida"] is not True:

        resultado["accion"] = "solicitar_informacion"

        resultado["mensaje"] = validacion["mensaje"]

        resultado["pregunta"] = deepcopy(
            obtener_pregunta(
                estado["diagnostico"],
                estado["pregunta_actual"]
            )
        )

        return resultado

    # 6. Registrar la verificación

    registro = registrar_verificacion_agente(
        estado_temporal,
        validacion
    )

    if registro["exito"] is not True:

        resultado["mensaje"] = registro["mensaje"]

        return resultado

    # 7. Registrar la respuesta en el historial

    estado_temporal["historial"].append({

        "rol": "usuario",

        "mensaje": str(respuesta)

    })

    # 8. Procesar la transición correspondiente

    transicion = procesar_transicion_agente(
        estado_temporal,
        validacion
    )

    if transicion["exito"] is not True:

        resultado["mensaje"] = transicion["mensaje"]

        return resultado

    # 9. Preparar una estructura uniforme de pregunta

    pregunta = transicion["pregunta"]

    if pregunta is not None:

        pregunta = {
            "id_pregunta": estado_temporal["pregunta_actual"],
            "pregunta": pregunta["pregunta"],
            "tipo": pregunta["tipo"],
            "opciones": deepcopy(
                pregunta.get("opciones", {})
            )
        }

    # 10. Construir el mensaje del agente

    componentes_mensaje = []

    if transicion["recomendacion"]:

        componentes_mensaje.append(
            transicion["recomendacion"]
        )

    if pregunta is not None:

        componentes_mensaje.append(
            pregunta["pregunta"]
        )

    mensaje_agente = "\n".join(componentes_mensaje)

    if not mensaje_agente:

        mensaje_agente = transicion["mensaje"]

    # 11. Registrar la respuesta del agente

    estado_temporal["historial"].append({

        "rol": "asistente",

        "mensaje": mensaje_agente

    })

    # 12. Confirmar los cambios en el estado original

    estado.update(estado_temporal)

    # 13. Construir el resultado definitivo

    resultado.update({

        "exito": True,

        "accion": transicion["accion"],

        "diagnostico": estado["diagnostico"],

        "pregunta": pregunta,

        "recomendacion": transicion["recomendacion"],

        "solucionado": estado["solucionado"],

        "requiere_soporte": estado["requiere_soporte"],

        "mensaje": mensaje_agente

    })

    return resultado
