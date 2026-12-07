"""Agente principal de SISTIA 3.0."""

from .configuracion import cargar_configuraciones
from .diagnostico import obtener_pregunta
from .interaccion import procesar_estado_espera_agente
from .interaccion import procesar_interaccion_inicial
from .interaccion import procesar_interaccion_seguimiento
from copy import deepcopy

_configuracion = cargar_configuraciones()
estados_espera_funcion_principal = _configuracion['estados']['estados_espera']
estados_funcion_principal = _configuracion['estados']['estados']
matriz_transiciones_funcion_principal = _configuracion['estados']['matriz_transiciones']
campos_estado_funcion_principal = _configuracion['estados']['campos_estado']
campos_respuesta_funcion_principal = _configuracion['estados']['campos_respuesta']
estados_terminales_funcion_principal = _configuracion['estados']['estados_terminales']
del _configuracion


def procesar_interaccion_agente(

    estado,

    mensaje=None,

    ruta_imagen=None,

    respuesta=None

):

    """
    Coordina las interacciones conversacionales de SISTIA 3.0.

    Delega el procesamiento según el estado actual y protege
    la conversación ante operaciones inválidas o errores.
    """

    # --------------------------------------------------------
    # A. Construir respuesta pública base
    # --------------------------------------------------------

    contexto = estado if isinstance(estado, dict) else {}

    resultado_base = {

        "exito": False,

        "regla": None,

        "accion": None,

        "intencion": contexto.get("intencion"),

        "categoria_imagen": contexto.get("categoria_imagen"),

        "confianza_visual": contexto.get("confianza_visual"),

        "compatibilidad": None,

        "nivel_confianza": None,

        "diagnostico": contexto.get("diagnostico"),

        "pregunta": None,

        "recomendacion": None,

        "estado_conversacion": contexto.get(
            "estado_conversacion"
        ),

        "solucionado": contexto.get("solucionado", False),

        "requiere_soporte": contexto.get(
            "requiere_soporte", False
        ),

        "mensaje": "",

        "errores": []

    }


    # --------------------------------------------------------
    # B. Función auxiliar para rechazos controlados
    # --------------------------------------------------------

    def rechazar_interaccion(descripcion):

        resultado = deepcopy(resultado_base)

        resultado["mensaje"] = descripcion

        resultado["errores"] = [descripcion]

        return resultado


    # --------------------------------------------------------
    # C. Validar estructura del estado
    # --------------------------------------------------------

    if not isinstance(estado, dict):

        return rechazar_interaccion(
            "El estado conversacional debe ser un diccionario."
        )


    if set(estado.keys()) != campos_estado_funcion_principal:

        return rechazar_interaccion(
            "La estructura del estado conversacional es inválida."
        )


    if not isinstance(estado["historial"], list):

        return rechazar_interaccion(
            "El historial conversacional debe ser una lista."
        )


    if not isinstance(estado["verificaciones"], dict):

        return rechazar_interaccion(
            "El registro de verificaciones debe ser un diccionario."
        )


    if type(estado["solucionado"]) is not bool:

        return rechazar_interaccion(
            "El indicador de solución es inválido."
        )


    if type(estado["requiere_soporte"]) is not bool:

        return rechazar_interaccion(
            "El indicador de soporte es inválido."
        )


    origen = estado["estado_conversacion"]


    if (
        not isinstance(origen, str)
        or origen not in estados_funcion_principal
    ):

        return rechazar_interaccion(
            "El estado conversacional no está reconocido."
        )


    # --------------------------------------------------------
    # D. Proteger estados terminales
    # --------------------------------------------------------

    if origen == "finalizado":

        return rechazar_interaccion(
            "La conversación ha finalizado. "
            "Inicia una nueva conversación para atender otra incidencia."
        )


    if origen == "escalado":

        return rechazar_interaccion(
            "La incidencia ha sido derivada a soporte técnico. "
            "Inicia una nueva conversación para atender otra incidencia."
        )


    # --------------------------------------------------------
    # E. Validar tipos de entrada
    # --------------------------------------------------------

    parametros = {

        "mensaje": mensaje,

        "ruta_imagen": ruta_imagen,

        "respuesta": respuesta

    }


    for nombre, valor in parametros.items():

        if valor is not None and not isinstance(valor, str):

            return rechazar_interaccion(
                f"El parámetro '{nombre}' debe ser texto o None."
            )


    # --------------------------------------------------------
    # F. Validar parámetros según el estado
    # --------------------------------------------------------

    if origen in {

        "inicio",

        "esperando_informacion"

    }:

        if respuesta is not None:

            return rechazar_interaccion(
                "El estado actual requiere información textual "
                "o visual, no una respuesta de diagnóstico."
            )


    elif origen in {

        "esperando_confirmacion",

        "esperando_aclaracion",

        "en_diagnostico"

    }:

        if mensaje is not None or ruta_imagen is not None:

            return rechazar_interaccion(
                "El estado actual requiere responder "
                "a la interacción pendiente."
            )


    # --------------------------------------------------------
    # G. Procesar mediante estado temporal
    # --------------------------------------------------------

    try:

        estado_temporal = deepcopy(estado)


        # Interacción inicial

        if origen == "inicio":

            resultado = procesar_interaccion_inicial(

                estado_temporal,

                mensaje=mensaje,

                ruta_imagen=ruta_imagen

            )


        # Estados conversacionales de espera

        elif origen in estados_espera_funcion_principal:

            resultado = procesar_estado_espera_agente(

                estado_temporal,

                mensaje=mensaje,

                ruta_imagen=ruta_imagen,

                respuesta=respuesta

            )


        # Seguimiento de diagnóstico

        elif origen == "en_diagnostico":

            resultado = procesar_interaccion_seguimiento(

                estado_temporal,

                respuesta=respuesta

            )


        else:

            return rechazar_interaccion(
                "No existe un componente autorizado para este estado."
            )


        # ----------------------------------------------------
        # H. Validar estructura pública
        # ----------------------------------------------------

        if not isinstance(resultado, dict):

            return rechazar_interaccion(
                "El componente generó una respuesta inválida."
            )


        if set(resultado.keys()) != campos_respuesta_funcion_principal:

            return rechazar_interaccion(
                "La estructura pública de respuesta es inválida."
            )


        if type(resultado["exito"]) is not bool:

            return rechazar_interaccion(
                "El indicador de éxito de la respuesta es inválido."
            )


        if not isinstance(resultado["errores"], list):

            return rechazar_interaccion(
                "La estructura de errores es inválida."
            )


        if (
            not isinstance(resultado["mensaje"], str)
            or not resultado["mensaje"].strip()
        ):

            return rechazar_interaccion(
                "El componente no generó un mensaje válido."
            )


        # ----------------------------------------------------
        # I. Validar estructura temporal
        # ----------------------------------------------------

        if set(estado_temporal.keys()) != campos_estado_funcion_principal:

            return rechazar_interaccion(
                "El componente modificó la estructura interna."
            )


        if not isinstance(estado_temporal["historial"], list):

            return rechazar_interaccion(
                "El historial resultante es inválido."
            )


        if not isinstance(estado_temporal["verificaciones"], dict):

            return rechazar_interaccion(
                "Las verificaciones resultantes son inválidas."
            )


        # ----------------------------------------------------
        # J. Gestionar operaciones rechazadas
        # ----------------------------------------------------

        if resultado["exito"] is False:

            if estado_temporal != estado:

                return rechazar_interaccion(
                    "La operación rechazada intentó modificar el estado."
                )


            if resultado["estado_conversacion"] != origen:

                return rechazar_interaccion(
                    "La respuesta rechazada presenta un estado inconsistente."
                )


            return deepcopy(resultado)


        # ----------------------------------------------------
        # K. Validar transición conversacional
        # ----------------------------------------------------

        destino = estado_temporal["estado_conversacion"]


        if not isinstance(destino, str):

            return rechazar_interaccion(
                "El estado conversacional resultante es inválido."
            )


        if destino not in matriz_transiciones_funcion_principal[origen]:

            return rechazar_interaccion(
                "La transición conversacional resultante "
                "no está autorizada."
            )


        # ----------------------------------------------------
        # L. Validar coherencia entre estado y respuesta
        # ----------------------------------------------------

        campos_coherencia = [

            "estado_conversacion",

            "intencion",

            "categoria_imagen",

            "confianza_visual",

            "diagnostico",

            "solucionado",

            "requiere_soporte"

        ]


        for campo in campos_coherencia:

            if resultado[campo] != estado_temporal[campo]:

                return rechazar_interaccion(
                    f"Inconsistencia entre estado y respuesta: {campo}."
                )


        # ----------------------------------------------------
        # M. Validar indicadores de diagnóstico
        # ----------------------------------------------------

        solucionado = estado_temporal["solucionado"]

        requiere_soporte = estado_temporal["requiere_soporte"]


        if type(solucionado) is not bool:

            return rechazar_interaccion(
                "El indicador resultante de solución es inválido."
            )


        if type(requiere_soporte) is not bool:

            return rechazar_interaccion(
                "El indicador resultante de soporte es inválido."
            )


        indicadores_esperados = {

            "finalizado": (True, False),

            "escalado": (False, True)

        }


        indicadores = indicadores_esperados.get(

            destino,

            (False, False)

        )


        if (solucionado, requiere_soporte) != indicadores:

            return rechazar_interaccion(
                "Los indicadores no corresponden al estado resultante."
            )


        # ----------------------------------------------------
        # N. Validar pregunta activa
        # ----------------------------------------------------

        if destino == "en_diagnostico":

            diagnostico = estado_temporal["diagnostico"]

            id_pregunta = estado_temporal["pregunta_actual"]


            if not isinstance(diagnostico, str):

                return rechazar_interaccion(
                    "El diagnóstico resultante es inválido."
                )


            if not isinstance(id_pregunta, str):

                return rechazar_interaccion(
                    "La pregunta activa es inválida."
                )


            pregunta_catalogo = obtener_pregunta(

                diagnostico,

                id_pregunta

            )


            if pregunta_catalogo is None:

                return rechazar_interaccion(
                    "La pregunta activa no existe en el catálogo."
                )


            pregunta_esperada = {

                "id_pregunta": id_pregunta,

                "pregunta": pregunta_catalogo["pregunta"],

                "tipo": pregunta_catalogo["tipo"],

                "opciones": deepcopy(
                    pregunta_catalogo["opciones"]
                )

            }


            if resultado["pregunta"] != pregunta_esperada:

                return rechazar_interaccion(
                    "La pregunta pública no coincide con el catálogo."
                )


        elif destino in estados_espera_funcion_principal:

            if (
                estado_temporal["diagnostico"] is not None
                or estado_temporal["pregunta_actual"] is not None
                or estado_temporal["verificaciones"] != {}
            ):

                return rechazar_interaccion(
                    "El estado de espera contiene un diagnóstico activo."
                )


            if resultado["pregunta"] is not None:

                return rechazar_interaccion(
                    "El estado de espera contiene una pregunta técnica."
                )


        elif destino in estados_terminales_funcion_principal:

            if (
                estado_temporal["pregunta_actual"] is not None
                or resultado["pregunta"] is not None
            ):

                return rechazar_interaccion(
                    "El estado terminal conserva una pregunta activa."
                )


        # ----------------------------------------------------
        # O. Proteger historial conversacional
        # ----------------------------------------------------

        historial_original = estado["historial"]

        historial_resultante = estado_temporal["historial"]


        if (
            historial_resultante[:len(historial_original)]
            != historial_original
        ):

            return rechazar_interaccion(
                "El componente modificó el historial anterior."
            )


        # ----------------------------------------------------
        # P. Preparar confirmación de cambios
        # ----------------------------------------------------

        estado_confirmado = deepcopy(estado_temporal)

        respuesta_confirmada = deepcopy(resultado)


    except Exception as error:

        return rechazar_interaccion(

            "No fue posible completar la interacción. "

            f"Error: {type(error).__name__}."

        )


    # --------------------------------------------------------
    # Q. Confirmar cambios
    # --------------------------------------------------------

    estado.update(estado_confirmado)

    return respuesta_confirmada
