"""Gestión de interacción conversacional de SISTIA 3.0."""

from .configuracion import cargar_configuraciones
from .decision import consultar_compatibilidad
from .decision import evaluar_confianza_visual
from .diagnostico import iniciar_diagnostico_agente
from .diagnostico import obtener_pregunta
from .diagnostico import procesar_respuesta_agente
from .estados import actualizar_estado_agente
from .estados import integrar_decision_agente
from .percepcion import percibir_entrada
from copy import deepcopy
import unicodedata as unicodedata

_configuracion = cargar_configuraciones()
catalogo_respuestas_confirmacion = _configuracion['integracion']['catalogo_respuestas_confirmacion']
diagnosticos_multimodales = _configuracion['diagnosticos_multimodales']
matriz_compatibilidad = _configuracion['matriz_compatibilidad']
diagnosticos_visuales_aclaracion = _configuracion['diagnosticos_visuales_aclaracion']
campos_estado_integracion_espera = _configuracion['integracion']['campos_estado_integracion_espera']
estados_espera_integracion = _configuracion['integracion']['estados_espera_integracion']
campos_respuesta_integracion_espera = _configuracion['integracion']['campos_respuesta_integracion_espera']
matriz_transiciones_integracion_espera = _configuracion['integracion']['matriz_transiciones_integracion_espera']
del _configuracion


def procesar_interaccion_inicial(
    estado,
    mensaje=None,
    ruta_imagen=None
):

    # 1. Crear estructura de respuesta

    resultado = {
        "exito": False,
        "regla": None,
        "accion": None,
        "intencion": estado["intencion"],
        "categoria_imagen": estado["categoria_imagen"],
        "confianza_visual": estado["confianza_visual"],
        "compatibilidad": None,
        "nivel_confianza": None,
        "diagnostico": estado["diagnostico"],
        "pregunta": None,
        "recomendacion": None,
        "estado_conversacion": estado["estado_conversacion"],
        "solucionado": estado["solucionado"],
        "requiere_soporte": estado["requiere_soporte"],
        "mensaje": None,
        "errores": []
    }


    # 2. Verificar el estado de la conversación

    if estado["estado_conversacion"] != "inicio":

        resultado["mensaje"] = (
            "La conversación ya ha sido iniciada."
        )

        return resultado


    # 3. Crear una copia temporal del estado

    estado_temporal = deepcopy(estado)


    # 4. Procesar las entradas del colaborador

    percepcion = percibir_entrada(
        mensaje=mensaje,
        ruta_imagen=ruta_imagen
    )


    # 5. Actualizar el estado interno

    actualizar_estado_agente(
        estado_temporal,
        percepcion,
        es_seguimiento=False
    )


    # 6. Consultar el mecanismo de decisión multimodal

    decision = integrar_decision_agente(
        estado_temporal,
        percepcion
    )


    # 7. Recuperar la acción seleccionada

    accion = decision["accion"]

    mensaje_agente = decision["mensaje"]

    pregunta = None

    recomendacion = None


    # ==========================================
    # 8. EJECUTAR LA ACCIÓN CORRESPONDIENTE
    # ==========================================

    # Solicitar información adicional

    if accion == "solicitar_informacion":

        estado_temporal["estado_conversacion"] = (
            "esperando_informacion"
        )


    # Solicitar confirmación visual

    elif accion == "solicitar_confirmacion":

        estado_temporal["estado_conversacion"] = (
            "esperando_confirmacion"
        )


    # Aclarar predicciones contradictorias

    elif accion == "aclarar_contradiccion":

        estado_temporal["estado_conversacion"] = (
            "esperando_aclaracion"
        )


    # Iniciar un procedimiento de diagnóstico

    elif accion == "iniciar_diagnostico":

        inicio = iniciar_diagnostico_agente(
            estado_temporal,
            decision["diagnostico"]
        )

        if inicio["exito"] is not True:

            resultado["mensaje"] = inicio["mensaje"]

            return resultado

        pregunta = inicio["pregunta"]

        recomendacion = decision["mensaje"]

        mensaje_agente = "\n".join([

            decision["mensaje"],

            inicio["mensaje"],

            pregunta["pregunta"]

        ])


    # Gestionar acciones desconocidas

    else:

        resultado["mensaje"] = (
            "No fue posible identificar una acción válida."
        )

        return resultado


    # 9. Registrar la respuesta del agente

    estado_temporal["historial"].append({

        "rol": "asistente",

        "mensaje": mensaje_agente

    })


    # 10. Confirmar los cambios en el estado original

    estado.update(estado_temporal)


    # 11. Construir la respuesta definitiva

    resultado.update({

        "exito": True,

        "regla": decision["regla"],

        "accion": accion,

        "intencion": estado["intencion"],

        "categoria_imagen": estado["categoria_imagen"],

        "confianza_visual": estado["confianza_visual"],

        "compatibilidad": decision["compatibilidad"],

        "nivel_confianza": decision["nivel_confianza"],

        "diagnostico": estado["diagnostico"],

        "pregunta": pregunta,

        "recomendacion": recomendacion,

        "estado_conversacion": estado["estado_conversacion"],

        "solucionado": estado["solucionado"],

        "requiere_soporte": estado["requiere_soporte"],

        "mensaje": mensaje_agente,

        "errores": deepcopy(
            percepcion.get("errores", [])
        )

    })

    return resultado


def procesar_interaccion_seguimiento(
    estado,
    respuesta=None
):

    # ==============================================
    # 1. CONSTRUIR LA ESTRUCTURA DE RESPUESTA
    # ==============================================

    resultado = {

        "exito": False,

        "regla": None,

        "accion": None,

        "intencion": estado["intencion"],

        "categoria_imagen": estado["categoria_imagen"],

        "confianza_visual": estado["confianza_visual"],

        "compatibilidad": None,

        "nivel_confianza": None,

        "diagnostico": estado["diagnostico"],

        "pregunta": None,

        "recomendacion": None,

        "estado_conversacion": estado["estado_conversacion"],

        "solucionado": estado["solucionado"],

        "requiere_soporte": estado["requiere_soporte"],

        "mensaje": None,

        "errores": []

    }


    # ==============================================
    # 2. CONSULTAR EL ESTADO CONVERSACIONAL
    # ==============================================

    estado_actual = estado["estado_conversacion"]


    # ==============================================
    # 3. PROTEGER CONVERSACIONES NO INICIADAS
    # ==============================================

    if estado_actual == "inicio":

        resultado["mensaje"] = (
            "La conversación todavía no ha sido iniciada. "
            "Describe primero la incidencia técnica."
        )

        return resultado


    # ==============================================
    # 4. PROTEGER CONVERSACIONES FINALIZADAS
    # ==============================================

    if estado_actual == "finalizado":

        resultado["mensaje"] = (
            "El procedimiento de diagnóstico ha finalizado. "
            "Si presentas otra incidencia, inicia una nueva conversación."
        )

        return resultado


    # ==============================================
    # 5. PROTEGER CONVERSACIONES ESCALADAS
    # ==============================================

    if estado_actual == "escalado":

        resultado["mensaje"] = (
            "La incidencia requiere atención del departamento "
            "de sistemas. El procedimiento ha concluido."
        )

        return resultado


    # ==============================================
    # 6. IDENTIFICAR ESTADOS DE ESPERA
    # ==============================================

    estados_espera = [

        "esperando_informacion",

        "esperando_confirmacion",

        "esperando_aclaracion"

    ]

    if estado_actual in estados_espera:

        resultado["mensaje"] = (
            "La conversación requiere información, "
            "confirmación o aclaración antes de continuar "
            "con el diagnóstico."
        )

        return resultado


    # ==============================================
    # 7. VALIDAR EL ESTADO CONVERSACIONAL
    # ==============================================

    if estado_actual != "en_diagnostico":

        resultado["mensaje"] = (
            "El estado conversacional no es válido "
            "para procesar una respuesta de diagnóstico."
        )

        return resultado


    # ==============================================
    # 8. VALIDAR EL DIAGNÓSTICO ACTIVO
    # ==============================================

    if estado["diagnostico"] is None:

        resultado["mensaje"] = (
            "No existe un procedimiento de diagnóstico activo."
        )

        return resultado


    # ==============================================
    # 9. VALIDAR LA PREGUNTA PENDIENTE
    # ==============================================

    if estado["pregunta_actual"] is None:

        resultado["mensaje"] = (
            "No existe una pregunta pendiente de responder."
        )

        return resultado


    # ==============================================
    # 10. CREAR UNA COPIA TEMPORAL DEL ESTADO
    # ==============================================

    estado_temporal = deepcopy(estado)


    # ==============================================
    # 11. PROCESAR LA RESPUESTA DEL COLABORADOR
    # ==============================================

    resultado_gestor = procesar_respuesta_agente(

        estado_temporal,

        respuesta

    )


    # ==============================================
    # 12. VALIDAR EL RESULTADO DEL GESTOR
    # ==============================================

    if resultado_gestor["exito"] is not True:

        resultado["accion"] = resultado_gestor.get("accion")

        resultado["mensaje"] = resultado_gestor["mensaje"]

        resultado["recomendacion"] = resultado_gestor.get(
            "recomendacion"
        )


        # Recuperar la pregunta interna del catálogo

        pregunta_interna = obtener_pregunta(

            estado["diagnostico"],

            estado["pregunta_actual"]

        )


        # Construir la estructura pública de la pregunta

        if pregunta_interna is not None:

            resultado["pregunta"] = {

                "id_pregunta": estado["pregunta_actual"],

                "pregunta": pregunta_interna["pregunta"],

                "tipo": pregunta_interna["tipo"],

                "opciones": deepcopy(
                    pregunta_interna.get("opciones", {})
                )

            }


        return resultado


    # ==============================================
    # 13. ACTUALIZAR EL ESTADO ORIGINAL
    # ==============================================

    estado.update(estado_temporal)


    # ==============================================
    # 14. INTEGRAR EL RESULTADO DE SEGUIMIENTO
    # ==============================================

    resultado.update({

        "exito": True,

        "accion": resultado_gestor["accion"],

        "intencion": estado["intencion"],

        "categoria_imagen": estado["categoria_imagen"],

        "confianza_visual": estado["confianza_visual"],

        "diagnostico": estado["diagnostico"],

        "pregunta": deepcopy(
            resultado_gestor["pregunta"]
        ),

        "recomendacion": resultado_gestor["recomendacion"],

        "estado_conversacion": estado["estado_conversacion"],

        "solucionado": estado["solucionado"],

        "requiere_soporte": estado["requiere_soporte"],

        "mensaje": resultado_gestor["mensaje"]

    })


    # ==============================================
    # 15. DEVOLVER EL RESULTADO
    # ==============================================

    return resultado


def normalizar_respuesta_confirmacion(respuesta):

    # Validar el tipo de dato

    if not isinstance(respuesta, str):

        return None


    # Convertir a minúsculas

    respuesta_normalizada = respuesta.lower()


    # Separar caracteres y acentos

    respuesta_normalizada = unicodedata.normalize(

        "NFD",

        respuesta_normalizada

    )


    # Eliminar marcas de acentuación

    respuesta_normalizada = "".join(

        caracter

        for caracter in respuesta_normalizada

        if unicodedata.category(caracter) != "Mn"

    )


    # Eliminar espacios iniciales, finales y repetidos

    respuesta_normalizada = " ".join(

        respuesta_normalizada.split()

    )


    return respuesta_normalizada


def validar_respuesta_confirmacion(estado, respuesta=None):


    # --------------------------------------------------
    # 3.1. Crear la estructura del resultado
    # --------------------------------------------------

    estado_actual = (

        estado.get("estado_conversacion")

        if isinstance(estado, dict)

        else None

    )


    resultado = {

        "exito": False,

        "estado_conversacion": estado_actual,

        "respuesta_original": deepcopy(respuesta),

        "respuesta_normalizada": None,

        "accion": None,

        "mensaje": None

    }


    # --------------------------------------------------
    # 3.2. Validar la estructura del estado
    # --------------------------------------------------

    if not isinstance(estado, dict):

        resultado["mensaje"] = (
            "La estructura del estado conversacional "
            "no es válida."
        )

        return resultado


    # --------------------------------------------------
    # 3.3. Validar el estado conversacional
    # --------------------------------------------------

    if (

        not isinstance(estado_actual, str)

        or estado_actual not in catalogo_respuestas_confirmacion

    ):

        resultado["mensaje"] = (
            "El estado conversacional no permite "
            "procesar confirmaciones o aclaraciones."
        )

        return resultado


    # --------------------------------------------------
    # 3.4. Validar el tipo de respuesta
    # --------------------------------------------------

    if not isinstance(respuesta, str):

        resultado["mensaje"] = (
            "La respuesta debe proporcionarse como texto."
        )

        return resultado


    # --------------------------------------------------
    # 3.5. Normalizar la respuesta
    # --------------------------------------------------

    respuesta_normalizada = (
        normalizar_respuesta_confirmacion(respuesta)
    )


    resultado["respuesta_normalizada"] = (
        respuesta_normalizada
    )


    # --------------------------------------------------
    # 3.6. Validar respuestas vacías
    # --------------------------------------------------

    if not respuesta_normalizada:

        resultado["mensaje"] = (
            "Por favor, proporciona una respuesta."
        )

        return resultado


    # --------------------------------------------------
    # 3.7. Recuperar las opciones permitidas
    # --------------------------------------------------

    configuracion = (
        catalogo_respuestas_confirmacion[estado_actual]
    )


    opciones = configuracion["opciones"]


    # --------------------------------------------------
    # 3.8. Buscar una equivalencia válida
    # --------------------------------------------------

    for id_opcion, datos_opcion in opciones.items():

        if respuesta_normalizada in datos_opcion["equivalencias"]:


            resultado["exito"] = True

            resultado["accion"] = datos_opcion["accion"]

            resultado["mensaje"] = (
                datos_opcion["descripcion"]
            )


            return resultado


    # --------------------------------------------------
    # 3.9. Rechazar respuestas no reconocidas
    # --------------------------------------------------

    resultado["mensaje"] = (
        "La respuesta no corresponde a las opciones "
        "disponibles. Selecciona una opción válida."
    )


    return resultado


def procesar_informacion_adicional(
    estado,
    mensaje=None,
    ruta_imagen=None
):

    # ==================================================
    # 1. GENERAR RESPUESTA ESTANDARIZADA
    # ==================================================

    resultado = {

        "exito": False,

        "regla": None,

        "accion": None,

        "intencion": estado["intencion"],

        "categoria_imagen": estado["categoria_imagen"],

        "confianza_visual": estado["confianza_visual"],

        "compatibilidad": None,

        "nivel_confianza": None,

        "diagnostico": estado["diagnostico"],

        "pregunta": None,

        "recomendacion": None,

        "estado_conversacion": estado["estado_conversacion"],

        "solucionado": estado["solucionado"],

        "requiere_soporte": estado["requiere_soporte"],

        "mensaje": None,

        "errores": []

    }


    # ==================================================
    # 2. VALIDAR ESTADO CONVERSACIONAL
    # ==================================================

    if estado["estado_conversacion"] != "esperando_informacion":

        resultado["mensaje"] = (
            "La conversación no se encuentra esperando "
            "información adicional."
        )

        return resultado


    # ==================================================
    # 3. VALIDAR CONSISTENCIA DEL ESTADO
    # ==================================================

    if (
        estado["diagnostico"] is not None

        or estado["pregunta_actual"] is not None

        or estado["solucionado"]

        or estado["requiere_soporte"]

        or estado["verificaciones"]
    ):

        resultado["mensaje"] = (
            "El estado interno presenta inconsistencias "
            "para procesar información adicional."
        )

        return resultado


    # ==================================================
    # 4. VALIDAR LAS NUEVAS ENTRADAS
    # ==================================================

    if mensaje is not None and not isinstance(mensaje, str):

        resultado["accion"] = "solicitar_informacion"

        resultado["mensaje"] = (
            "La descripción de la incidencia debe "
            "proporcionarse como texto."
        )

        return resultado


    if ruta_imagen is not None and not isinstance(ruta_imagen, str):

        resultado["accion"] = "solicitar_informacion"

        resultado["mensaje"] = (
            "La ruta de la imagen debe proporcionarse "
            "como texto."
        )

        return resultado


    mensaje = mensaje.strip() if mensaje is not None else None

    ruta_imagen = (
        ruta_imagen.strip()
        if ruta_imagen is not None
        else None
    )


    mensaje = mensaje or None

    ruta_imagen = ruta_imagen or None


    if mensaje is None and ruta_imagen is None:

        resultado["accion"] = "solicitar_informacion"

        resultado["mensaje"] = (
            "Proporciona información adicional sobre "
            "la incidencia o adjunta una fotografía."
        )

        return resultado


    # ==================================================
    # 5. CREAR COPIA TEMPORAL DEL ESTADO
    # ==================================================

    estado_temporal = deepcopy(estado)


    # ==================================================
    # 6. PROCESAR NUEVA INFORMACIÓN
    # ==================================================

    percepcion = percibir_entrada(

        mensaje=mensaje,

        ruta_imagen=ruta_imagen

    )


    # ==================================================
    # 7. ACTUALIZAR CONTEXTO MULTIMODAL
    # ==================================================

    actualizar_estado_agente(

        estado_temporal,

        percepcion,

        es_seguimiento=False

    )


    # ==================================================
    # 8. INTEGRAR NUEVA DECISIÓN
    # ==================================================

    decision = integrar_decision_agente(

        estado_temporal,

        percepcion

    )


    accion = decision["accion"]

    mensaje_agente = decision["mensaje"]

    pregunta = None

    recomendacion = None


    # ==================================================
    # 9. PROCESAR LA ACCIÓN IDENTIFICADA
    # ==================================================

    if accion == "solicitar_informacion":

        estado_temporal["estado_conversacion"] = (
            "esperando_informacion"
        )


    elif accion == "solicitar_confirmacion":

        estado_temporal["estado_conversacion"] = (
            "esperando_confirmacion"
        )


    elif accion == "aclarar_contradiccion":

        estado_temporal["estado_conversacion"] = (
            "esperando_aclaracion"
        )


    elif accion == "iniciar_diagnostico":

        inicio = iniciar_diagnostico_agente(

            estado_temporal,

            decision["diagnostico"]

        )


        if inicio["exito"] is not True:

            resultado["mensaje"] = inicio["mensaje"]

            resultado["errores"] = deepcopy(
                percepcion.get("errores", [])
            )

            return resultado


        pregunta = deepcopy(inicio["pregunta"])

        recomendacion = decision["mensaje"]


        mensaje_agente = "\n".join([

            decision["mensaje"],

            inicio["mensaje"],

            pregunta["pregunta"]

        ])


    else:

        resultado["mensaje"] = (
            "No fue posible identificar una acción válida "
            "para continuar la conversación."
        )

        return resultado


    # ==================================================
    # 10. ACTUALIZAR HISTORIAL CONVERSACIONAL
    # ==================================================

    estado_temporal["historial"].append({

        "rol": "asistente",

        "mensaje": mensaje_agente

    })


    # ==================================================
    # 11. CONFIRMAR CAMBIOS EN EL ESTADO ORIGINAL
    # ==================================================

    estado.update(estado_temporal)


    # ==================================================
    # 12. GENERAR RESPUESTA FINAL
    # ==================================================

    resultado.update({

        "exito": True,

        "regla": decision["regla"],

        "accion": accion,

        "intencion": estado["intencion"],

        "categoria_imagen": estado["categoria_imagen"],

        "confianza_visual": estado["confianza_visual"],

        "compatibilidad": decision["compatibilidad"],

        "nivel_confianza": decision["nivel_confianza"],

        "diagnostico": estado["diagnostico"],

        "pregunta": pregunta,

        "recomendacion": recomendacion,

        "estado_conversacion": estado["estado_conversacion"],

        "solucionado": estado["solucionado"],

        "requiere_soporte": estado["requiere_soporte"],

        "mensaje": mensaje_agente,

        "errores": deepcopy(
            percepcion.get("errores", [])
        )

    })


    return resultado


def procesar_confirmacion_visual(estado, respuesta=None):

    # ==================================================
    # 1. ESTRUCTURA ESTANDARIZADA DE RESPUESTA
    # ==================================================

    resultado = {

        "exito": False,
        "regla": None,
        "accion": None,
        "intencion": estado["intencion"],
        "categoria_imagen": estado["categoria_imagen"],
        "confianza_visual": estado["confianza_visual"],
        "compatibilidad": None,
        "nivel_confianza": None,
        "diagnostico": estado["diagnostico"],
        "pregunta": None,
        "recomendacion": None,
        "estado_conversacion": estado["estado_conversacion"],
        "solucionado": estado["solucionado"],
        "requiere_soporte": estado["requiere_soporte"],
        "mensaje": None,
        "errores": []

    }


    # ==================================================
    # 2. VALIDAR ESTADO CONVERSACIONAL
    # ==================================================

    if estado["estado_conversacion"] != (
        "esperando_confirmacion"
    ):

        resultado["mensaje"] = (

            "La conversación no se encuentra "
            "esperando una confirmación visual."

        )

        return resultado


    # ==================================================
    # 3. VALIDAR CONSISTENCIA INTERNA
    # ==================================================

    if (

        estado["diagnostico"] is not None

        or estado["pregunta_actual"] is not None

        or estado["solucionado"]

        or estado["requiere_soporte"]

        or estado["verificaciones"]

    ):

        resultado["mensaje"] = (

            "El estado interno presenta inconsistencias "
            "para procesar la confirmación visual."

        )

        return resultado


    # ==================================================
    # 4. VALIDAR CONTEXTO VISUAL
    # ==================================================

    categoria = estado["categoria_imagen"]

    confianza = estado["confianza_visual"]

    intencion = estado["intencion"]


    categorias_validas = {

        categoria_visual

        for categorias in matriz_compatibilidad.values()

        for categoria_visual in categorias

    }


    nivel_confianza = evaluar_confianza_visual(
        confianza
    )


    if (

        not isinstance(categoria, str)

        or categoria not in categorias_validas

        or nivel_confianza not in {"baja", "media"}

    ):

        resultado["mensaje"] = (

            "No existe un contexto visual válido "
            "pendiente de confirmación."

        )

        return resultado


    if intencion is not None and (

        not isinstance(intencion, str)

        or intencion not in matriz_compatibilidad

    ):

        resultado["mensaje"] = (

            "La intención textual almacenada "
            "no corresponde a una categoría válida."

        )

        return resultado


    # ==================================================
    # 5. VALIDAR RESPUESTA DEL COLABORADOR
    # ==================================================

    validacion = validar_respuesta_confirmacion(

        estado,

        respuesta

    )


    if validacion["exito"] is not True:

        resultado["mensaje"] = validacion["mensaje"]

        resultado["accion"] = "solicitar_confirmacion"

        return resultado


    accion_confirmacion = validacion["accion"]


    # ==================================================
    # 6. CREAR COPIA TEMPORAL DEL ESTADO
    # ==================================================

    estado_temporal = deepcopy(estado)


    accion = None

    diagnostico = None

    pregunta = None

    recomendacion = None

    mensaje_agente = None


    # ==================================================
    # 7. CONFIRMACIÓN VISUAL POSITIVA
    # ==================================================

    if accion_confirmacion == "confirmar_visual":

        compatibilidad = consultar_compatibilidad(

            estado_temporal["intencion"],

            estado_temporal["categoria_imagen"]

        )


        # Contexto compatible.

        if compatibilidad == "compatible":

            diagnostico = diagnosticos_multimodales.get(

                (

                    estado_temporal["intencion"],

                    estado_temporal["categoria_imagen"]

                ),

                estado_temporal["intencion"]

            )


            accion = "iniciar_diagnostico"


            mensaje_agente = (

                "Gracias por confirmar la identificación "
                "visual. La información es compatible "
                "con la incidencia reportada."

            )


        # Contexto contradictorio.

        elif compatibilidad == "contradictoria":

            accion = "aclarar_contradiccion"


            estado_temporal["estado_conversacion"] = (

                "esperando_aclaracion"

            )


            mensaje_agente = (

                "Gracias por confirmar la identificación "
                "visual. Sin embargo, la descripción y "
                "la imagen corresponden a incidencias "
                "diferentes. Indica cuál deseas atender."

            )


        # Contexto indeterminado o insuficiente.

        elif compatibilidad in {

            "indeterminada",

            "informacion_insuficiente"

        }:

            accion = "solicitar_informacion"


            estado_temporal["estado_conversacion"] = (

                "esperando_informacion"

            )


            mensaje_agente = (

                "Gracias por confirmar la identificación "
                "visual. Necesito más información para "
                "determinar el procedimiento de diagnóstico."

            )


    # ==================================================
    # 8. CONFIRMACIÓN VISUAL NEGATIVA
    # ==================================================

    elif accion_confirmacion == "rechazar_visual":

        # Descartar el contexto visual activo.

        estado_temporal["categoria_imagen"] = None

        estado_temporal["confianza_visual"] = None


        # Continuar mediante la intención textual.

        if estado_temporal["intencion"] is not None:

            diagnostico = estado_temporal["intencion"]

            accion = "iniciar_diagnostico"


            mensaje_agente = (

                "Gracias por la aclaración. Descartaremos "
                "la identificación visual y continuaremos "
                "mediante la descripción de la incidencia."

            )


        else:

            accion = "solicitar_informacion"


            estado_temporal["estado_conversacion"] = (

                "esperando_informacion"

            )


            mensaje_agente = (

                "La identificación visual ha sido descartada. "
                "Describe el problema técnico o proporciona "
                "una nueva fotografía."

            )


    # ==================================================
    # 9. CONFIRMACIÓN INDETERMINADA
    # ==================================================

    elif accion_confirmacion == "solicitar_informacion":

        accion = "solicitar_informacion"


        estado_temporal["estado_conversacion"] = (

            "esperando_informacion"

        )


        mensaje_agente = (

            "Entendido. Conservaremos la información "
            "disponible, pero la identificación visual "
            "permanece sin confirmar. Describe el problema "
            "con mayor detalle o adjunta otra fotografía."

        )


    # ==================================================
    # 10. VALIDAR ACCIÓN RESULTANTE
    # ==================================================

    if accion not in {

        "iniciar_diagnostico",

        "aclarar_contradiccion",

        "solicitar_informacion"

    }:

        resultado["mensaje"] = (

            "No fue posible determinar una acción válida "
            "después de la confirmación visual."

        )

        return resultado


    # ==================================================
    # 11. INICIAR PROCEDIMIENTO CUANDO CORRESPONDA
    # ==================================================

    if accion == "iniciar_diagnostico":

        inicio = iniciar_diagnostico_agente(

            estado_temporal,

            diagnostico

        )


        if inicio["exito"] is not True:

            resultado["mensaje"] = inicio["mensaje"]

            return resultado


        pregunta = deepcopy(inicio["pregunta"])

        recomendacion = mensaje_agente


        mensaje_agente = "\n".join([

            mensaje_agente,

            inicio["mensaje"],

            pregunta["pregunta"]

        ])


    # ==================================================
    # 12. EVALUAR CONTEXTO RESULTANTE
    # ==================================================

    compatibilidad = consultar_compatibilidad(

        estado_temporal["intencion"],

        estado_temporal["categoria_imagen"]

    )


    nivel_confianza = evaluar_confianza_visual(

        estado_temporal["confianza_visual"]

    )


    # ==================================================
    # 13. REGISTRAR INTERACCIÓN EN EL HISTORIAL
    # ==================================================

    estado_temporal["historial"].append({

        "rol": "usuario",

        "mensaje": respuesta.strip()

    })


    estado_temporal["historial"].append({

        "rol": "asistente",

        "mensaje": mensaje_agente

    })


    # ==================================================
    # 14. CONFIRMAR ACTUALIZACIÓN DEL ESTADO
    # ==================================================

    estado.update(estado_temporal)


    # ==================================================
    # 15. GENERAR RESPUESTA PÚBLICA
    # ==================================================

    resultado.update({

        "exito": True,

        "regla": None,

        "accion": accion,

        "intencion": estado["intencion"],

        "categoria_imagen": estado["categoria_imagen"],

        "confianza_visual": estado["confianza_visual"],

        "compatibilidad": compatibilidad,

        "nivel_confianza": nivel_confianza,

        "diagnostico": estado["diagnostico"],

        "pregunta": pregunta,

        "recomendacion": recomendacion,

        "estado_conversacion": estado["estado_conversacion"],

        "solucionado": estado["solucionado"],

        "requiere_soporte": estado["requiere_soporte"],

        "mensaje": mensaje_agente,

        "errores": []

    })


    return resultado


def procesar_aclaracion_contradiccion(
    estado,
    respuesta=None
):

    # ----------------------------------------------
    # 4.1. CONSTRUIR RESPUESTA ESTANDARIZADA
    # ----------------------------------------------

    resultado = {

        "exito": False,

        "regla": None,

        "accion": None,

        "intencion": estado["intencion"],

        "categoria_imagen": estado["categoria_imagen"],

        "confianza_visual": estado["confianza_visual"],

        "compatibilidad": None,

        "nivel_confianza": None,

        "diagnostico": estado["diagnostico"],

        "pregunta": None,

        "recomendacion": None,

        "estado_conversacion": (
            estado["estado_conversacion"]
        ),

        "solucionado": estado["solucionado"],

        "requiere_soporte": estado["requiere_soporte"],

        "mensaje": None,

        "errores": []

    }


    # ----------------------------------------------
    # 4.2. VALIDAR ESTADO CONVERSACIONAL
    # ----------------------------------------------

    if estado["estado_conversacion"] != (
        "esperando_aclaracion"
    ):

        resultado["mensaje"] = (

            "La conversación no se encuentra "
            "esperando una aclaración de contradicciones."

        )

        return resultado


    # ----------------------------------------------
    # 4.3. VALIDAR CONSISTENCIA INTERNA
    # ----------------------------------------------

    if (

        estado["diagnostico"] is not None

        or estado["pregunta_actual"] is not None

        or estado["solucionado"]

        or estado["requiere_soporte"]

        or estado["verificaciones"]

    ):

        resultado["mensaje"] = (

            "El estado interno presenta inconsistencias "
            "para procesar la aclaración."

        )

        return resultado


    # ----------------------------------------------
    # 4.4. VALIDAR CONTEXTO MULTIMODAL
    # ----------------------------------------------

    intencion = estado["intencion"]

    categoria = estado["categoria_imagen"]

    confianza = estado["confianza_visual"]


    categorias_validas = {

        categoria_visual

        for categorias in matriz_compatibilidad.values()

        for categoria_visual in categorias

    }


    if (

        not isinstance(intencion, str)

        or intencion not in matriz_compatibilidad

    ):

        resultado["mensaje"] = (

            "No existe una intención textual válida "
            "para procesar la contradicción."

        )

        return resultado


    if (

        not isinstance(categoria, str)

        or categoria not in categorias_validas

    ):

        resultado["mensaje"] = (

            "No existe una categoría visual válida "
            "para procesar la contradicción."

        )

        return resultado


    nivel_confianza = evaluar_confianza_visual(
        confianza
    )


    if nivel_confianza not in {

        "baja",
        "media",
        "alta"

    }:

        resultado["mensaje"] = (

            "La confianza visual almacenada "
            "no es válida."

        )

        return resultado


    compatibilidad = consultar_compatibilidad(

        intencion,

        categoria

    )


    if compatibilidad != "contradictoria":

        resultado["mensaje"] = (

            "El contexto multimodal almacenado "
            "no corresponde a una contradicción."

        )

        return resultado


    # ----------------------------------------------
    # 4.5. VALIDAR RESPUESTA HUMANA
    # ----------------------------------------------

    validacion = validar_respuesta_confirmacion(

        estado,

        respuesta

    )


    if validacion["exito"] is not True:

        resultado["accion"] = (
            "aclarar_contradiccion"
        )

        resultado["mensaje"] = (
            validacion["mensaje"]
        )

        return resultado


    accion_aclaracion = validacion["accion"]


    # ----------------------------------------------
    # 4.6. CREAR ESTADO TEMPORAL
    # ----------------------------------------------

    estado_temporal = deepcopy(estado)


    accion = None

    diagnostico = None

    pregunta = None

    recomendacion = None

    mensaje_agente = None


    # ----------------------------------------------
    # 4.7. SELECCIONAR INFORMACIÓN TEXTUAL
    # ----------------------------------------------

    if accion_aclaracion == "seleccionar_texto":

        estado_temporal["categoria_imagen"] = None

        estado_temporal["confianza_visual"] = None


        diagnostico = estado_temporal["intencion"]


        accion = "iniciar_diagnostico"


        mensaje_agente = (

            "Gracias por la aclaración. "
            "Atenderemos la incidencia descrita "
            "en el texto y descartaremos la "
            "identificación visual contradictoria."

        )


    # ----------------------------------------------
    # 4.8. SELECCIONAR INFORMACIÓN VISUAL
    # ----------------------------------------------

    elif accion_aclaracion == "seleccionar_imagen":

        if categoria not in diagnosticos_visuales_aclaracion:

            resultado["mensaje"] = (

                "No existe una correspondencia definida "
                "para la categoría visual seleccionada."

            )

            return resultado


        diagnostico = diagnosticos_visuales_aclaracion[
            categoria
        ]


        estado_temporal["intencion"] = None


        if diagnostico is not None:

            accion = "iniciar_diagnostico"


            mensaje_agente = (

                "Gracias por la aclaración. "
                "Atenderemos la incidencia identificada "
                "en la imagen y descartaremos la "
                "intención textual contradictoria."

            )


        else:

            accion = "solicitar_informacion"


            estado_temporal["estado_conversacion"] = (
                "esperando_informacion"
            )


            mensaje_agente = (

                "La imagen seleccionada puede corresponder "
                "a diferentes incidencias técnicas. "
                "Describe el problema identificado "
                "en la imagen para determinar el "
                "procedimiento adecuado."

            )


    # ----------------------------------------------
    # 4.9. SOLICITAR INFORMACIÓN ADICIONAL
    # ----------------------------------------------

    elif accion_aclaracion == "solicitar_informacion":

        accion = "solicitar_informacion"


        estado_temporal["estado_conversacion"] = (
            "esperando_informacion"
        )


        mensaje_agente = (

            "Entendido. Conservaremos la información "
            "disponible. Describe con mayor detalle "
            "la incidencia que deseas atender o "
            "proporciona una nueva fotografía."

        )


    # ----------------------------------------------
    # 4.10. VALIDAR ACCIÓN RESULTANTE
    # ----------------------------------------------

    if accion not in {

        "iniciar_diagnostico",

        "solicitar_informacion"

    }:

        resultado["mensaje"] = (

            "No fue posible determinar una acción "
            "válida después de la aclaración."

        )

        return resultado


    # ----------------------------------------------
    # 4.11. INICIAR DIAGNÓSTICO
    # ----------------------------------------------

    if accion == "iniciar_diagnostico":

        inicio = iniciar_diagnostico_agente(

            estado_temporal,

            diagnostico

        )


        if inicio["exito"] is not True:

            resultado["mensaje"] = inicio["mensaje"]

            return resultado


        pregunta = deepcopy(inicio["pregunta"])


        recomendacion = mensaje_agente


        mensaje_agente = "\n".join([

            mensaje_agente,

            inicio["mensaje"],

            pregunta["pregunta"]

        ])


    # ----------------------------------------------
    # 4.12. ACTUALIZAR CONTEXTO RESULTANTE
    # ----------------------------------------------

    compatibilidad = consultar_compatibilidad(

        estado_temporal["intencion"],

        estado_temporal["categoria_imagen"]

    )


    nivel_confianza = evaluar_confianza_visual(

        estado_temporal["confianza_visual"]

    )


    # ----------------------------------------------
    # 4.13. ACTUALIZAR HISTORIAL
    # ----------------------------------------------

    estado_temporal["historial"].append({

        "rol": "usuario",

        "mensaje": respuesta.strip()

    })


    estado_temporal["historial"].append({

        "rol": "asistente",

        "mensaje": mensaje_agente

    })


    # ----------------------------------------------
    # 4.14. APLICAR CAMBIOS AL ESTADO ORIGINAL
    # ----------------------------------------------

    estado.update(estado_temporal)


    # ----------------------------------------------
    # 4.15. CONSTRUIR RESPUESTA FINAL
    # ----------------------------------------------

    resultado.update({

        "exito": True,

        "regla": None,

        "accion": accion,

        "intencion": estado["intencion"],

        "categoria_imagen": estado["categoria_imagen"],

        "confianza_visual": estado["confianza_visual"],

        "compatibilidad": compatibilidad,

        "nivel_confianza": nivel_confianza,

        "diagnostico": estado["diagnostico"],

        "pregunta": pregunta,

        "recomendacion": recomendacion,

        "estado_conversacion": (
            estado["estado_conversacion"]
        ),

        "solucionado": estado["solucionado"],

        "requiere_soporte": estado["requiere_soporte"],

        "mensaje": mensaje_agente,

        "errores": []

    })


    return resultado


def procesar_estado_espera_agente(
    estado,
    mensaje=None,
    ruta_imagen=None,
    respuesta=None
):

    """
    Coordina los tres estados de espera del agente.

    Delega el procesamiento al componente responsable
    y protege el estado conversacional mediante una
    copia temporal.

    Parámetros:
        estado: Diccionario del estado conversacional.
        mensaje: Nueva descripción de la incidencia.
        ruta_imagen: Ruta de una nueva imagen.
        respuesta: Decisión humana.

    Retorna:
        Diccionario público estandarizado de 16 campos.
    """


    # ----------------------------------------------
    # 4.1. Construir respuesta pública base
    # ----------------------------------------------

    contexto = estado if isinstance(estado, dict) else {}


    resultado = {

        "exito": False,

        "regla": None,

        "accion": None,

        "intencion": contexto.get("intencion"),

        "categoria_imagen": contexto.get(
            "categoria_imagen"
        ),

        "confianza_visual": contexto.get(
            "confianza_visual"
        ),

        "compatibilidad": None,

        "nivel_confianza": None,

        "diagnostico": contexto.get("diagnostico"),

        "pregunta": None,

        "recomendacion": None,

        "estado_conversacion": contexto.get(
            "estado_conversacion"
        ),

        "solucionado": contexto.get(
            "solucionado", False
        ),

        "requiere_soporte": contexto.get(
            "requiere_soporte", False
        ),

        "mensaje": None,

        "errores": []

    }


    # Función interna para generar rechazos uniformes.

    def rechazar(mensaje_error):

        resultado["mensaje"] = mensaje_error

        resultado["errores"] = [mensaje_error]

        return deepcopy(resultado)


    # ----------------------------------------------
    # 4.2. Validar tipo del estado
    # ----------------------------------------------

    if not isinstance(estado, dict):

        return rechazar(
            "El estado conversacional debe ser "
            "un diccionario."
        )


    # ----------------------------------------------
    # 4.3. Validar estructura interna
    # ----------------------------------------------

    if set(estado) != campos_estado_integracion_espera:

        return rechazar(
            "La estructura del estado conversacional "
            "no contiene los campos requeridos."
        )


    if not isinstance(estado["historial"], list):

        return rechazar(
            "El historial conversacional debe ser "
            "una lista."
        )


    if not isinstance(estado["verificaciones"], dict):

        return rechazar(
            "Las verificaciones deben almacenarse "
            "en un diccionario."
        )


    if type(estado["solucionado"]) is not bool:

        return rechazar(
            "El indicador solucionado debe ser booleano."
        )


    if type(estado["requiere_soporte"]) is not bool:

        return rechazar(
            "El indicador requiere_soporte debe "
            "ser booleano."
        )


    # ----------------------------------------------
    # 4.4. Validar estado conversacional autorizado
    # ----------------------------------------------

    estado_origen = estado["estado_conversacion"]


    if not isinstance(estado_origen, str):

        return rechazar(
            "El estado conversacional debe ser texto."
        )


    if estado_origen not in estados_espera_integracion:

        return rechazar(
            "El estado conversacional actual no "
            "corresponde a un estado de espera autorizado."
        )


    # ----------------------------------------------
    # 4.5. Validar tipos de parámetros
    # ----------------------------------------------

    parametros = {

        "mensaje": mensaje,

        "ruta_imagen": ruta_imagen,

        "respuesta": respuesta

    }


    for nombre, valor in parametros.items():

        if valor is not None and not isinstance(valor, str):

            return rechazar(
                f"El parámetro {nombre} debe ser "
                "texto o None."
            )


    # ----------------------------------------------
    # 4.6. Validar compatibilidad de parámetros
    # ----------------------------------------------

    if estado_origen == "esperando_informacion":

        if respuesta is not None:

            return rechazar(
                "El estado esperando_informacion "
                "no admite el parámetro respuesta."
            )


    elif estado_origen in {

        "esperando_confirmacion",

        "esperando_aclaracion"

    }:

        if mensaje is not None or ruta_imagen is not None:

            return rechazar(
                "El estado conversacional actual "
                "requiere una decisión humana y no "
                "admite nueva información multimodal."
            )


    # ----------------------------------------------
    # 4.7. Procesar mediante una copia temporal
    # ----------------------------------------------

    try:

        estado_temporal = deepcopy(estado)


        # ------------------------------------------
        # 4.8. Seleccionar componente responsable
        # ------------------------------------------

        if estado_origen == "esperando_informacion":

            respuesta_componente = (
                procesar_informacion_adicional(

                    estado_temporal,

                    mensaje=mensaje,

                    ruta_imagen=ruta_imagen

                )
            )


        elif estado_origen == "esperando_confirmacion":

            respuesta_componente = (
                procesar_confirmacion_visual(

                    estado_temporal,

                    respuesta=respuesta

                )
            )


        else:

            respuesta_componente = (
                procesar_aclaracion_contradiccion(

                    estado_temporal,

                    respuesta=respuesta

                )
            )


        # ------------------------------------------
        # 4.9. Validar estructura pública
        # ------------------------------------------

        if not isinstance(respuesta_componente, dict):

            return rechazar(
                "El componente no generó una "
                "respuesta pública válida."
            )


        if set(respuesta_componente) != (
            campos_respuesta_integracion_espera
        ):

            return rechazar(
                "La estructura de la respuesta pública "
                "no coincide con el contrato establecido."
            )


        if type(respuesta_componente["exito"]) is not bool:

            return rechazar(
                "El indicador de éxito del componente "
                "no es válido."
            )


        if not isinstance(
            respuesta_componente["errores"], list
        ):

            return rechazar(
                "La estructura de errores del componente "
                "no es válida."
            )


        if not isinstance(
            respuesta_componente["mensaje"], str
        ) or not respuesta_componente["mensaje"].strip():

            return rechazar(
                "El componente no generó un mensaje válido."
            )


        # ------------------------------------------
        # 4.10. Validar estructura interna resultante
        # ------------------------------------------

        if set(estado_temporal) != (
            campos_estado_integracion_espera
        ):

            return rechazar(
                "El componente modificó la estructura "
                "interna del estado conversacional."
            )


        if not isinstance(
            estado_temporal["historial"], list
        ):

            return rechazar(
                "El historial resultante no es válido."
            )


        if not isinstance(
            estado_temporal["verificaciones"], dict
        ):

            return rechazar(
                "Las verificaciones resultantes "
                "no son válidas."
            )


        # ------------------------------------------
        # 4.11. Gestionar operaciones no exitosas
        # ------------------------------------------

        if respuesta_componente["exito"] is False:

            if estado_temporal != estado:

                return rechazar(
                    "El componente intentó modificar "
                    "el estado durante una operación "
                    "no exitosa."
                )


            if respuesta_componente[
                "estado_conversacion"
            ] != estado_origen:

                return rechazar(
                    "La respuesta de rechazo contiene "
                    "un estado conversacional inconsistente."
                )


            return deepcopy(respuesta_componente)


        # ------------------------------------------
        # 4.12. Validar transición conversacional
        # ------------------------------------------

        estado_destino = estado_temporal[
            "estado_conversacion"
        ]


        if not isinstance(estado_destino, str):

            return rechazar(
                "El estado conversacional resultante "
                "no es válido."
            )


        transicion_permitida = (
            matriz_transiciones_integracion_espera
            .get(estado_origen, {})
            .get(estado_destino, False)
        )


        if transicion_permitida is not True:

            return rechazar(
                "La transición conversacional "
                "resultante no está autorizada."
            )


        # ------------------------------------------
        # 4.13. Validar coherencia pública e interna
        # ------------------------------------------

        campos_coherencia = {

            "estado_conversacion": "estado_conversacion",

            "intencion": "intencion",

            "categoria_imagen": "categoria_imagen",

            "confianza_visual": "confianza_visual",

            "diagnostico": "diagnostico",

            "solucionado": "solucionado",

            "requiere_soporte": "requiere_soporte"

        }


        for campo_publico, campo_interno in (
            campos_coherencia.items()
        ):

            if respuesta_componente[campo_publico] != (
                estado_temporal[campo_interno]
            ):

                return rechazar(
                    "Inconsistencia entre la respuesta "
                    f"pública y el estado: {campo_publico}."
                )


        # ------------------------------------------
        # 4.14. Validar indicadores resultantes
        # ------------------------------------------

        if estado_temporal["solucionado"] is not False:

            return rechazar(
                "Una interacción de espera no debe "
                "finalizar directamente una incidencia."
            )


        if estado_temporal["requiere_soporte"] is not False:

            return rechazar(
                "Una interacción de espera no debe "
                "escalar directamente una incidencia."
            )


        if estado_temporal["verificaciones"] != {}:

            return rechazar(
                "No deben registrarse verificaciones "
                "técnicas durante una interacción de espera."
            )


        # ------------------------------------------
        # 4.15. Validar diagnóstico y pregunta
        # ------------------------------------------

        if estado_destino == "en_diagnostico":

            diagnostico = estado_temporal["diagnostico"]

            pregunta_actual = estado_temporal[
                "pregunta_actual"
            ]


            if not isinstance(diagnostico, str):

                return rechazar(
                    "El diagnóstico resultante no es válido."
                )


            if not isinstance(pregunta_actual, str):

                return rechazar(
                    "La pregunta actual no es válida."
                )


            pregunta_catalogo = obtener_pregunta(

                diagnostico,

                pregunta_actual

            )


            if pregunta_catalogo is None:

                return rechazar(
                    "La pregunta resultante no existe "
                    "en el catálogo de diagnóstico."
                )


            pregunta_esperada = {

                "id_pregunta": pregunta_actual,

                "pregunta": deepcopy(
                    pregunta_catalogo["pregunta"]
                ),

                "tipo": deepcopy(
                    pregunta_catalogo["tipo"]
                ),

                "opciones": deepcopy(
                    pregunta_catalogo["opciones"]
                )

            }


            if respuesta_componente["pregunta"] != (
                pregunta_esperada
            ):

                return rechazar(
                    "La pregunta pública no coincide "
                    "con la pregunta del diagnóstico."
                )


        else:

            if estado_temporal["diagnostico"] is not None:

                return rechazar(
                    "Un estado de espera no debe tener "
                    "un diagnóstico activo."
                )


            if estado_temporal["pregunta_actual"] is not None:

                return rechazar(
                    "Un estado de espera no debe tener "
                    "una pregunta técnica activa."
                )


            if respuesta_componente["pregunta"] is not None:

                return rechazar(
                    "La respuesta pública contiene "
                    "una pregunta técnica inesperada."
                )


        # ------------------------------------------
        # 4.16. Validar conservación del historial
        # ------------------------------------------

        historial_original = estado["historial"]

        historial_resultante = estado_temporal["historial"]


        if historial_resultante[
            :len(historial_original)
        ] != historial_original:

            return rechazar(
                "El componente modificó el historial "
                "original de la conversación."
            )


        # ------------------------------------------
        # 4.17. Preparar copias independientes
        # ------------------------------------------

        estado_confirmado = deepcopy(estado_temporal)

        respuesta_confirmada = deepcopy(
            respuesta_componente
        )


    except Exception as error:

        # No se actualiza el estado original.

        return rechazar(

            "No fue posible completar la interacción "
            f"de espera. Error: {type(error).__name__}."

        )


    # ----------------------------------------------
    # 4.18. Confirmar cambios válidos
    # ----------------------------------------------

    estado.update(estado_confirmado)


    # ----------------------------------------------
    # 4.19. Devolver respuesta pública independiente
    # ----------------------------------------------

    return respuesta_confirmada
