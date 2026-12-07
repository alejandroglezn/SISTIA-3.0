# SISTIA 3.0

## Sistema Inteligente de Soporte Técnico con Inteligencia Artificial

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-red)
![Flask](https://img.shields.io/badge/Backend-Flask-green)
![TensorFlow](https://img.shields.io/badge/IA-TensorFlow-orange)
![Version](https://img.shields.io/badge/Version-3.0-blue)

## Información académica

- **Autor:** Alejandro González Navarro
- **Universidad:** Universidad Tecmilenio
- **Programa:** Maestría en Inteligencia Artificial
- **Profesora:** Alma Eliza Guerrero Sanchez
- **Proyecto:** SISTIA 3.0
- **Fecha:** Diciembre de 2026

## Descripción

SISTIA 3.0 es un prototipo académico de una aplicación web
inteligente orientada al diagnóstico inicial de incidencias
tecnológicas en el sector hotelero.

Integra procesamiento de lenguaje natural, visión por
computadora y un agente inteligente basado en reglas,
con gestión de estados y supervisión humana.

## Características principales

- Clasificación de incidencias mediante texto.
- Clasificación de imágenes mediante EfficientNetB0.
- Procesamiento de entradas multimodales.
- Evaluación de confianza visual.
- Confirmación humana ante incertidumbre.
- Procedimientos conversacionales de diagnóstico.
- Gestión de estados conversacionales.
- Escalamiento lógico de incidencias.
- API REST mediante Flask.
- Interfaz web mediante Streamlit.
- Persistencia de modelos entrenados.
- Arquitectura modular.

## Arquitectura general

```mermaid
flowchart TD
    A[Usuario] --> B[Interfaz Streamlit]
    B --> C[API REST Flask]
    C --> D[Agente inteligente]
    D --> E[Clasificador NLP]
    D --> F[Clasificador visual]
    E --> G[Decision multimodal]
    F --> G
    G --> H[Procedimientos de diagnostico]
    H --> I[Gestion de estados]
    I --> J[Respuesta al usuario]
    J --> B
```

## Tecnologías utilizadas

| Componente | Tecnología |
|---|---|
| Lenguaje | Python |
| Procesamiento textual | NLTK y Scikit-learn |
| Vectorización | TF-IDF |
| Clasificador textual | LinearSVC |
| Clasificador visual | EfficientNetB0 |
| Aprendizaje profundo | TensorFlow y Keras |
| Agente inteligente | Reglas y estados |
| Backend | Flask |
| Frontend | Streamlit |
| Comunicación | API REST / HTTP |
| Persistencia | Joblib, Keras y JSON |
| Entorno de desarrollo | Google Colab |

## Resultados de evaluación

| Indicador | Resultado |
|---|---:|
| Exactitud del modelo textual | 90 % |
| F1-score macro textual | 89.86 % |
| Exactitud del modelo visual | 90 % |
| F1-score macro visual | Aproximadamente 53 % |
| Validaciones oficiales | 1,052 |
| Validaciones complementarias | 1,728 |
| Escenarios de integración del agente | 7 de 7 |
| Pruebas de la API REST | 25 de 25 |
| Validación funcional web | 9 de 9 |
| Funciones modulares del agente | 26 |
| Reglas multimodales | 8 |
| Estados conversacionales | 7 |
| Procedimientos de diagnóstico | 10 |
| Preguntas de diagnóstico | 43 |
| Transiciones | 119 |
| Recuperación desde un entorno nuevo | 88.3 segundos |

Las 25 pruebas de la API REST están incluidas en las
validaciones complementarias.

Los resultados corresponden a escenarios académicos
controlados y no representan métricas de producción.

## Estructura del repositorio

```text
SISTIA-3.0/
├── agente/
├── api/
├── configuracion/
├── interfaz/
├── modelos/
├── requirements.txt
├── requirements-backend.txt
├── .gitignore
└── README.md
```

## Ejecución del backend

Desde la carpeta raíz del repositorio, utilizando un
entorno Python compatible:

```bash
pip install -r requirements-backend.txt
python -m nltk.downloader stopwords
python -m api.app
```

Dirección local de referencia:

http://127.0.0.1:5000

## Ejecución del frontend

Desde una segunda terminal ubicada en la carpeta raíz:

```bash
pip install -r requirements.txt
python -m streamlit run interfaz/app.py
```

Dirección local de referencia:

http://localhost:8501

La dirección de la API puede configurarse mediante la
variable de entorno SISTIA_API_URL.

Las instrucciones corresponden al entorno de referencia
del proyecto. La instalación independiente en otros
entornos requiere validación adicional.

## Servicios de la API REST

| Método | Endpoint | Función |
|---|---|---|
| GET | /health | Disponibilidad del servicio |
| POST | /sesion | Crear una sesión |
| GET | /sesion/<id> | Consultar una sesión |
| DELETE | /sesion/<id> | Eliminar una sesión |
| POST | /chat | Procesar una interacción |

## Despliegue público

Arquitectura prevista:

- GitHub: repositorio de código fuente.
- Streamlit Community Cloud: interfaz web.
- Cloudflare Tunnel: comunicación con la API.
- Google Colab: ejecución del backend.
- Google Drive: almacenamiento persistente.

URL pública: pendiente de validación.

## Consideraciones éticas

El diseño de SISTIA 3.0 considera los principios de:

- Imparcialidad.
- Explicabilidad.
- Robustez.
- Transparencia.
- Privacidad.
- Supervisión humana.

No deben proporcionarse credenciales, datos personales
de huéspedes ni información confidencial de la organización.

## Limitaciones

- Conjunto de imágenes reducido y desequilibrado.
- Categorías de clasificación delimitadas.
- Sesiones almacenadas temporalmente en memoria.
- Dependencia de la disponibilidad del backend.
- Sin pruebas de carga en condiciones productivas.
- Sin autenticación en la API original.
- Sin reparación automática de equipos.
- Sin generación automática de tickets.

## Mejoras futuras

- Ampliación de los conjuntos de datos.
- Mejora de los modelos de clasificación.
- Comprensión de respuestas conversacionales.
- Autenticación y control de acceso.
- Persistencia de sesiones.
- Integración con plataformas de gestión de incidencias.
- Infraestructura dedicada.
- Pruebas de rendimiento y concurrencia.
- Programa piloto con usuarios reales.

## Estado del proyecto

Prototipo académico funcional e integrado.

El proyecto no corresponde a una implementación
productiva ni sustituye al personal especializado
de soporte técnico.

---

**SISTIA 3.0 | Alejandro González Navarro | 2026**
