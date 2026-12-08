
"""
SISTIA 3.0
Interfaz gráfica del agente inteligente de soporte técnico.
"""

import os
import requests
import streamlit as st


# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

st.set_page_config(

    page_title="SISTIA 3.0 | Soporte inteligente",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="expanded"

)

API_URL = os.environ.get(

    "SISTIA_API_URL",
    "http://127.0.0.1:5000"

).rstrip("/")

TIEMPO_ESPERA = 120


# ============================================================
# ESTILOS VISUALES
# ============================================================

st.markdown("""
<style>

.stApp {
    background-color: #f4f6fa;
    color: #172033;
}

[data-testid="stSidebar"] {
    background-color: #10243b;
}

[data-testid="stSidebar"] * {
    color: #ffffff;
}

.sistia-header {
    background: linear-gradient(135deg, #10243b, #245b91);
    padding: 28px;
    border-radius: 14px;
    color: white;
    margin-bottom: 22px;
}

.sistia-header h1 {
    color: white;
    margin: 0;
    font-size: 36px;
}

.sistia-header p {
    color: #dce9f7;
    margin-top: 8px;
    font-size: 16px;
}

.stButton > button {
    border-radius: 8px;
    min-height: 42px;
}

[data-testid="stChatMessage"] {
    border-radius: 12px;
    padding: 12px;
}



/* SISTIA 3.0 - Ajustes finales de contraste */

[data-testid="stSidebar"] button {
    background-color: #ffffff !important;
    color: #10243b !important;
}

[data-testid="stSidebar"] button * {
    color: #10243b !important;
}

[data-testid="stSidebar"] button:hover {
    background-color: #dce9f7 !important;
    border-color: #245b91 !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"],
[data-testid="stSidebar"] [data-testid="stAlert"] * {
    color: #172033 !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"]
[data-testid="stMarkdownContainer"] {
    font-weight: 500;
}


</style>
""", unsafe_allow_html=True)


# ============================================================
# CATÁLOGOS DE PRESENTACIÓN
# ============================================================

nombres_diagnosticos = {

    "impresoras": "Impresoras",
    "atasco_papel": "Atasco de papel",
    "computadoras": "Computadoras",
    "monitor_sin_senal": "Monitor sin señal",
    "error_computadora": "Error de computadora",
    "internet": "Conectividad e internet",
    "sistemas": "Sistemas informáticos",
    "correo": "Correo electrónico",
    "error_sistemas": "Error de sistemas",
    "error_correo": "Error de correo"

}

nombres_estados = {

    "inicio": "Nueva conversación",
    "en_diagnostico": "Diagnóstico en proceso",
    "esperando_informacion": "Esperando información",
    "esperando_confirmacion": "Esperando confirmación",
    "esperando_aclaracion": "Esperando aclaración",
    "finalizado": "Diagnóstico finalizado",
    "escalado": "Requiere soporte técnico"

}


# ============================================================
# COMUNICACIÓN CON API REST
# ============================================================

def solicitar_api(metodo, endpoint, **kwargs):

    token = os.environ.get("SISTIA_API_TOKEN", "")

    headers = dict(kwargs.pop("headers", {}) or {})

    if token:
        headers["Authorization"] = f"Bearer {token}"

    kwargs["headers"] = headers


    try:

        respuesta = requests.request(

            metodo,
            API_URL + endpoint,
            timeout=TIEMPO_ESPERA,
            **kwargs

        )

        datos = respuesta.json()

        if not respuesta.ok:

            st.error(

                datos.get(
                    "error",
                    "No fue posible completar la solicitud."
                )

            )

            return None

        return datos

    except requests.exceptions.RequestException:

        st.error(
            "No fue posible establecer comunicación "
            "con el servicio de SISTIA."
        )

        return None

    except ValueError:

        st.error(
            "El servidor devolvió una respuesta no válida."
        )

        return None


# ============================================================
# ADMINISTRACIÓN DE SESIONES
# ============================================================

def iniciar_conversacion():

    datos = solicitar_api(

        "POST",
        "/sesion"

    )

    if datos is None:

        return False

    st.session_state.id_sesion = datos["id_sesion"]

    st.session_state.estado_agente = datos["estado"]

    st.session_state.ultimo_resultado = None

    st.session_state.mensajes = [

        {

            "rol": "assistant",
            "contenido": datos["mensaje"]

        }

    ]

    st.session_state.version_carga = (

        st.session_state.get("version_carga", 0) + 1

    )

    return True


def reiniciar_conversacion():

    id_anterior = st.session_state.get("id_sesion")

    if id_anterior:

        solicitar_api(

            "DELETE",
            f"/sesion/{id_anterior}"

        )

    st.session_state.pop("id_sesion", None)

    iniciar_conversacion()


# ============================================================
# PROCESAMIENTO DE INTERACCIONES
# ============================================================

def enviar_interaccion(

    mensaje=None,
    respuesta=None,
    imagen=None,
    etiqueta_respuesta=None

):

    datos = {

        "id_sesion": st.session_state.id_sesion

    }

    if mensaje is not None:

        datos["mensaje"] = mensaje

    if respuesta is not None:

        datos["respuesta"] = respuesta

    with st.spinner("SISTIA está analizando la información..."):

        if imagen is not None:

            resultado_api = solicitar_api(

                "POST",
                "/chat",

                data=datos,

                files={

                    "imagen": (

                        imagen.name,
                        imagen.getvalue(),
                        imagen.type

                    )

                }

            )

        else:

            resultado_api = solicitar_api(

                "POST",
                "/chat",
                json=datos

            )

    if resultado_api is None:

        return False

    resultado = resultado_api["resultado"]

    contenido_usuario = (

        etiqueta_respuesta
        or respuesta
        or mensaje
        or "Imagen de incidencia"

    )

    registro_usuario = {

        "rol": "user",
        "contenido": contenido_usuario

    }

    if imagen is not None:

        registro_usuario["imagen"] = imagen.getvalue()

    st.session_state.mensajes.append(
        registro_usuario
    )

    st.session_state.mensajes.append({

        "rol": "assistant",

        "contenido": (

            resultado.get("mensaje")
            or "No fue posible procesar la interacción."

        )

    })

    st.session_state.estado_agente = resultado_api["estado"]

    st.session_state.ultimo_resultado = resultado

    st.session_state.version_carga += 1

    return True


# ============================================================
# ENCABEZADO PRINCIPAL
# ============================================================

st.markdown("""
<div class="sistia-header">

<h1>💻 SISTIA 3.0</h1>

<p>Sistema Inteligente de Soporte Técnico con Inteligencia Artificial</p>

<p>Asistente multimodal de diagnóstico tecnológico</p>

</div>
""", unsafe_allow_html=True)


# ============================================================
# COMPROBAR DISPONIBILIDAD DE LA API
# ============================================================

servicio = solicitar_api(

    "GET",
    "/health"

)

if servicio is None:

    st.warning(
        "El servicio de inteligencia artificial no está disponible."
    )

    st.stop()


if "id_sesion" not in st.session_state:

    if not iniciar_conversacion():

        st.stop()


estado = st.session_state.estado_agente

ultimo_resultado = st.session_state.ultimo_resultado

estado_actual = estado["estado_conversacion"]


# ============================================================
# BARRA LATERAL
# ============================================================

with st.sidebar:

    st.title("SISTIA 3.0")

    st.caption("Asistente inteligente de Sistemas")

    st.success("Servicio conectado")

    st.divider()

    st.subheader("Estado de la incidencia")

    st.write(

        nombres_estados.get(
            estado_actual,
            estado_actual
        )

    )

    diagnostico = estado.get("diagnostico")

    st.subheader("Diagnóstico")

    st.write(

        nombres_diagnosticos.get(
            diagnostico,
            diagnostico or "Sin determinar"
        )

    )

    st.subheader("Intención detectada")

    intencion = estado.get("intencion")

    st.write(

        nombres_diagnosticos.get(
            intencion,
            intencion or "Sin determinar"
        )

    )

    st.subheader("Clasificación visual")

    st.write(

        estado.get("categoria_imagen")
        or "Sin imagen analizada"

    )

    confianza = estado.get("confianza_visual")

    if confianza is not None:

        st.metric(

            "Confianza visual",
            f"{confianza:.2f}%"

        )

        st.progress(

            max(0.0, min(float(confianza) / 100, 1.0))

        )

    st.divider()

    if st.button(

        "🔄 Nueva conversación",
        use_container_width=True

    ):

        reiniciar_conversacion()

        st.rerun()

    st.divider()

    st.caption("Tecnologías utilizadas")

    st.write("• TF-IDF y SVM")
    st.write("• EfficientNetB0")
    st.write("• Agente basado en reglas")
    st.write("• Flask REST API")
    st.write("• Streamlit")

    st.caption("Prototipo académico | SISTIA 3.0")


# ============================================================
# ÁREA PRINCIPAL DE CONVERSACIÓN
# ============================================================

st.subheader("Asistente de soporte técnico")

for registro in st.session_state.mensajes:

    avatar = (

        "💻" if registro["rol"] == "assistant"
        else "👤"

    )

    with st.chat_message(

        registro["rol"],
        avatar=avatar

    ):

        st.write(registro["contenido"])

        if "imagen" in registro:

            st.image(

                registro["imagen"],
                width=280

            )


# ============================================================
# ESTADOS TERMINALES
# ============================================================

if estado_actual == "finalizado":

    st.success(

        "Diagnóstico finalizado. "
        "El procedimiento registra la incidencia como solucionada."

    )

    st.info(

        "Puedes iniciar una nueva conversación "
        "si necesitas reportar otra incidencia."

    )


elif estado_actual == "escalado":

    st.warning(

        "La incidencia requiere atención "
        "del departamento de Sistemas."

    )

    st.info(

        "Contacta al equipo de soporte técnico "
        "para continuar con la atención."

    )


# ============================================================
# CAPTURA DE INCIDENCIA INICIAL O INFORMACIÓN ADICIONAL
# ============================================================

elif estado_actual in [

    "inicio",
    "esperando_informacion"

]:

    with st.form(

        key=f"formulario_{st.session_state.version_carga}",
        clear_on_submit=False

    ):

        mensaje = st.text_area(

            "Describe la incidencia tecnológica",

            placeholder=(
                "Ejemplo: Mi computadora enciende, "
                "pero no muestra imagen."
            ),

            height=100

        )

        imagen = st.file_uploader(

            "Adjuntar fotografía de la incidencia (opcional)",

            type=["jpg", "jpeg", "png", "webp"]

        )

        enviar = st.form_submit_button(

            "Enviar incidencia",
            use_container_width=True

        )

    if enviar:

        if not mensaje.strip() and imagen is None:

            st.warning(

                "Escribe una descripción o adjunta una imagen."

            )

        elif imagen is not None and imagen.size > 9 * 1024 * 1024:

            st.warning(

                "Selecciona una imagen menor de 9 MB."

            )

        else:

            if enviar_interaccion(

                mensaje=mensaje.strip() or None,
                imagen=imagen

            ):

                st.rerun()


# ============================================================
# PREGUNTAS DE DIAGNÓSTICO Y CONFIRMACIÓN
# ============================================================

else:

    pregunta = (

        ultimo_resultado.get("pregunta")
        if ultimo_resultado
        else None

    )

    if isinstance(pregunta, dict):

        texto_pregunta = pregunta.get("pregunta")

        if texto_pregunta:

            st.markdown("**" + texto_pregunta + "**")

        opciones = pregunta.get("opciones")

        if isinstance(opciones, dict) and opciones:

            st.caption("Selecciona una respuesta:")

            for clave, descripcion in opciones.items():

                if st.button(

                    str(descripcion),

                    key=(
                        f"opcion_"
                        f"{st.session_state.version_carga}_"
                        f"{clave}"
                    ),

                    use_container_width=True

                ):

                    if enviar_interaccion(

                        respuesta=str(clave),
                        etiqueta_respuesta=str(descripcion)

                    ):

                        st.rerun()

        else:

            respuesta = st.chat_input(

                "Escribe tu respuesta..."

            )

            if respuesta:

                if enviar_interaccion(

                    respuesta=respuesta

                ):

                    st.rerun()

    else:

        respuesta = st.chat_input(

            "Responde al asistente..."

        )

        if respuesta:

            if enviar_interaccion(

                respuesta=respuesta

            ):

                st.rerun()


# ============================================================
# PIE DE PÁGINA
# ============================================================

st.divider()

st.caption(

    "SISTIA 3.0 | Agente inteligente de soporte técnico | "
    "Proyecto académico de Inteligencia Artificial | 2026"

)
