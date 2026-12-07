"""Administración de estados del agente SISTIA 3.0."""


from .decision import tomar_decision_multimodal


def crear_estado_agente():

    estado = {
        "mensaje_usuario": None,
        "intencion": None,
        "categoria_imagen": None,
        "confianza_visual": None,
        "diagnostico": None,
        "verificaciones": {},
        "pregunta_actual": None,
        "historial": [],
        "solucionado": False,
        "requiere_soporte": False,
        "estado_conversacion": "inicio"
    }

    return estado


def actualizar_estado_agente(estado, percepcion,
                             es_seguimiento=False):

    # Recuperar los resultados de percepción

    mensaje = percepcion.get("mensaje_usuario")
    intencion = percepcion.get("intencion")
    categoria = percepcion.get("categoria_imagen")
    confianza = percepcion.get("confianza_visual")

    error_textual = percepcion.get("error_textual", False)
    error_visual = percepcion.get("error_visual", False)

    # Actualizar el mensaje del usuario

    if isinstance(mensaje, str) and mensaje.strip():

        estado["mensaje_usuario"] = mensaje.strip()

        # Registrar el mensaje en el historial

        estado["historial"].append({
            "rol": "usuario",
            "mensaje": mensaje.strip()
        })

    # Actualizar la intención textual

    if not error_textual and not es_seguimiento:

        if intencion is not None:

            estado["intencion"] = intencion

    # Actualizar la información visual

    if not error_visual:

        if categoria is not None and confianza is not None:

            estado["categoria_imagen"] = categoria
            estado["confianza_visual"] = confianza

    # Devolver el estado actualizado

    return estado


def integrar_decision_agente(estado, percepcion):

    # Recuperar la información del estado interno

    intencion = estado.get("intencion")
    categoria = estado.get("categoria_imagen")
    confianza = estado.get("confianza_visual")

    # Recuperar el indicador de error visual actual

    error_visual = percepcion.get("error_visual", False)

    # Evitar utilizar una imagen anterior cuando
    # se presenta un error visual en la entrada actual

    if error_visual:

        categoria = None
        confianza = None

    # Consultar el mecanismo de decisión multimodal

    decision = tomar_decision_multimodal(
        intencion=intencion,
        categoria_imagen=categoria,
        confianza_visual=confianza,
        error_visual=error_visual
    )

    # Registrar el diagnóstico seleccionado

    if decision["accion"] == "iniciar_diagnostico":

        estado["diagnostico"] = decision["diagnostico"]

    # Devolver la decisión estructurada

    return decision
