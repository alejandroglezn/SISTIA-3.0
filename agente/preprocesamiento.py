"""
SISTIA 3.0
Modulo de procesamiento del lenguaje natural.

Funciones originales recuperadas del notebook.
No requiere entrenamiento adicional.
"""

import re
import unicodedata

from nltk.tokenize import wordpunct_tokenize
from nltk.stem import SnowballStemmer

stopwords_sistia = set(['a', 'al', 'algo', 'algunas', 'algunos', 'ante', 'antes', 'como', 'con', 'contra', 'cual', 'cuando', 'de', 'del', 'desde', 'donde', 'durante', 'e', 'el', 'ella', 'ellas', 'ellos', 'en', 'entre', 'era', 'erais', 'eramos', 'eran', 'eras', 'eres', 'es', 'esa', 'esas', 'ese', 'eso', 'esos', 'esta', 'estaba', 'estabais', 'estabamos', 'estaban', 'estabas', 'estad', 'estada', 'estadas', 'estado', 'estados', 'estais', 'estamos', 'estan', 'estando', 'estar', 'estara', 'estaran', 'estaras', 'estare', 'estareis', 'estaremos', 'estaria', 'estariais', 'estariamos', 'estarian', 'estarias', 'estas', 'este', 'esteis', 'estemos', 'esten', 'estes', 'esto', 'estos', 'estoy', 'estuve', 'estuviera', 'estuvierais', 'estuvieramos', 'estuvieran', 'estuvieras', 'estuvieron', 'estuviese', 'estuvieseis', 'estuviesemos', 'estuviesen', 'estuvieses', 'estuvimos', 'estuviste', 'estuvisteis', 'estuvo', 'fue', 'fuera', 'fuerais', 'fueramos', 'fueran', 'fueras', 'fueron', 'fuese', 'fueseis', 'fuesemos', 'fuesen', 'fueses', 'fui', 'fuimos', 'fuiste', 'fuisteis', 'ha', 'habeis', 'habia', 'habiais', 'habiamos', 'habian', 'habias', 'habida', 'habidas', 'habido', 'habidos', 'habiendo', 'habra', 'habran', 'habras', 'habre', 'habreis', 'habremos', 'habria', 'habriais', 'habriamos', 'habrian', 'habrias', 'han', 'has', 'hasta', 'hay', 'haya', 'hayais', 'hayamos', 'hayan', 'hayas', 'he', 'hemos', 'hube', 'hubiera', 'hubierais', 'hubieramos', 'hubieran', 'hubieras', 'hubieron', 'hubiese', 'hubieseis', 'hubiesemos', 'hubiesen', 'hubieses', 'hubimos', 'hubiste', 'hubisteis', 'hubo', 'la', 'las', 'le', 'les', 'lo', 'los', 'mas', 'me', 'mi', 'mia', 'mias', 'mio', 'mios', 'mis', 'mucho', 'muchos', 'muy', 'nada', 'nos', 'nosotras', 'nosotros', 'nuestra', 'nuestras', 'nuestro', 'nuestros', 'o', 'os', 'otra', 'otras', 'otro', 'otros', 'para', 'pero', 'poco', 'por', 'porque', 'que', 'quien', 'quienes', 'se', 'sea', 'seais', 'seamos', 'sean', 'seas', 'sentid', 'sentida', 'sentidas', 'sentido', 'sentidos', 'sera', 'seran', 'seras', 'sere', 'sereis', 'seremos', 'seria', 'seriais', 'seriamos', 'serian', 'serias', 'si', 'siente', 'sintiendo', 'sobre', 'sois', 'somos', 'son', 'soy', 'su', 'sus', 'suya', 'suyas', 'suyo', 'suyos', 'tambien', 'tanto', 'te', 'tendra', 'tendran', 'tendras', 'tendre', 'tendreis', 'tendremos', 'tendria', 'tendriais', 'tendriamos', 'tendrian', 'tendrias', 'tened', 'teneis', 'tenemos', 'tenga', 'tengais', 'tengamos', 'tengan', 'tengas', 'tenia', 'teniais', 'teniamos', 'tenian', 'tenias', 'tenida', 'tenidas', 'tenido', 'tenidos', 'teniendo', 'ti', 'tienes', 'todo', 'todos', 'tu', 'tus', 'tuve', 'tuviera', 'tuvierais', 'tuvieramos', 'tuvieran', 'tuvieras', 'tuvieron', 'tuviese', 'tuvieseis', 'tuviesemos', 'tuviesen', 'tuvieses', 'tuvimos', 'tuviste', 'tuvisteis', 'tuvo', 'tuya', 'tuyas', 'tuyo', 'tuyos', 'un', 'una', 'uno', 'unos', 'vosotras', 'vosotros', 'vuestra', 'vuestras', 'vuestro', 'vuestros', 'y', 'ya', 'yo'])

stemmer = SnowballStemmer("spanish", ignore_stopwords=False)

def normalizar_texto(texto):

    # Convertir a minúsculas
    texto = texto.lower()

    # Eliminar acentos
    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    # Eliminar signos de puntuación
    texto = re.sub(r"[^a-z0-9\s]", " ", texto)

    # Eliminar espacios adicionales
    texto = re.sub(r"\s+", " ", texto).strip()

    return texto

def eliminar_stopwords(texto):

    # Normalizar el texto
    texto = normalizar_texto(texto)

    # Separar el texto en palabras
    tokens = wordpunct_tokenize(texto)

    # Eliminar stopwords
    tokens_filtrados = [
        palabra for palabra in tokens
        if palabra not in stopwords_sistia
    ]

    return tokens_filtrados

def aplicar_stemming(texto):

    # Aplicar el procesamiento anterior
    tokens = eliminar_stopwords(texto)

    # Reducir cada palabra a su raíz
    raices = [
        stemmer.stem(palabra)
        for palabra in tokens
    ]

    return raices

def preprocesar_texto(texto):

    # Normalización, tokenización y eliminación
    # de stopwords; después se aplica stemming
    raices = aplicar_stemming(texto)

    # Convertir las raíces nuevamente en una cadena
    texto_procesado = " ".join(raices)

    return texto_procesado
