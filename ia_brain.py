import os
import google.generativeai as genai
from dotenv import load_dotenv
import json

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Configuración para que responda siempre en JSON
generation_config = {
    "temperature": 0.2,
    "top_p": 0.95,
    "top_k": 64,
    "max_output_tokens": 8192,
    "response_mime_type": "application/json",
}

model = genai.GenerativeModel(
    model_name='gemini-2.5-flash',
    generation_config=generation_config
)

def planificar_busqueda(tema_usuario):
    """
    Genera consultas de búsqueda optimizadas para encontrar información sobre el tema.
    """
    prompt = f"""
    Eres un experto en búsqueda de información avanzada (OSINT/Research).
    El usuario quiere investigar sobre: "{tema_usuario}".
    
    Genera 3 consultas de búsqueda (keywords) distintas y efectivas para encontrar datos relevantes, precios, noticias o detalles técnicos sobre este tema.
    Evita consultas genéricas. Sé específico.
    
    Responde SOLO un array JSON de strings. Ejemplo: ["consulta 1", "consulta 2", "consulta 3"]
    """
    try:
        resp = model.generate_content(prompt)
        texto_resp = resp.text.strip()
        
        # Limpieza robusta de JSON (Markdown y espacios)
        if texto_resp.startswith("```json"):
            texto_resp = texto_resp[7:]
        elif texto_resp.startswith("```"):
            texto_resp = texto_resp[3:]
            
        if texto_resp.endswith("```"):
            texto_resp = texto_resp[:-3]
        
        resultado = json.loads(texto_resp)
        
        # Validación de tipo: Debe ser una lista de strings
        if isinstance(resultado, list) and all(isinstance(s, str) for s in resultado):
             return resultado
        else:
             print(f"⚠️ IA devolvió formato incorrecto en planificar_busqueda: {resultado}")
             return [tema_usuario]
             
    except Exception as e:
        print(f"⚠️ Fallo planificando búsqueda: {e}")
        # Fallback a la búsqueda original del usuario
        return [tema_usuario]

def generar_resumen_consolidado(textos_fuentes, query_usuario):
    """
    Analiza múltiples fuentes y genera un resumen ejecutivo y clasificación.
    """
    contexto_combinado = ""
    for i, txt in enumerate(textos_fuentes):
        contexto_combinado += f"\n--- FUENTE {i+1} ---\n{txt}\n"

    prompt = f"""
    Eres un Analista de Investigación Senior con IA. Tienes acceso a contenido extraído de varias webs sobre: "{query_usuario}".
    
    INFORMACIÓN EXTRAÍDA:
    {contexto_combinado}
    
    TAREA:
    1. CLASIFICACIÓN: Determina el tipo de contenido predominante (ej: "Noticias/Actualidad", "Documentación Técnica", "E-commerce/Precios", "Blog/Opinión", "Mixto").
    2. RESUMEN EJECUTIVO: Genera un resumen conciso (max 3 párrafos) que sintetice los hallazgos más importantes de estas fuentes para el usuario.
    3. PUNTOS CLAVE: Lista 3-5 bullets con los datos más relevantes (precios, fechas, hechos clave).
    
    Responde EXCLUSIVAMENTE en formato JSON:
    {{
        "clasificacion": "Tipo de contenido",
        "resumen": "Texto del resumen...",
        "puntos_clave": ["punto 1", "punto 2", "punto 3"]
    }}
    """
    
    try:
        resp = model.generate_content(prompt)
        texto_resp = resp.text.strip()
        if texto_resp.startswith("```json"): texto_resp = texto_resp[7:]
        if texto_resp.startswith("```"): texto_resp = texto_resp[3:]
        if texto_resp.endswith("```"): texto_resp = texto_resp[:-3]
        
        return json.loads(texto_resp)
    except Exception as e:
        print(f"⚠️ Error generando resumen IA: {e}")
        return {
            "clasificacion": "Sin Clasificar",
            "resumen": "No se pudo generar el resumen debido a un error en el análisis.",
            "puntos_clave": []
        }

def responder_chat_contexto(historial, contexto_fuentes, pregunta):
    """
    Responde preguntas del usuario basándose en el contexto extraído.
    """
    prompt = f"""
    Actúa como un Asistente de Investigación experto.
    
    CONTEXTO (Información extraída de webs):
    {contexto_fuentes}
    
    HISTORIAL DE CHAT:
    {historial}
    
    PREGUNTA DEL USUARIO: "{pregunta}"
    
    INSTRUCCIONES:
    - Responde basándote PRINCIPALMENTE en el contexto proporcionado.
    - Si la información no está en el contexto, dilo claramente, pero puedes aportar conocimiento general si es muy relevante (aclarando que es conocimiento general).
    - Sé directo y útil.
    """
    
    try:
        resp = model.generate_content(prompt)
        return resp.text
    except Exception as e:
        return f"Lo siento, tuve un problema procesando tu pregunta: {e}"

def extraer_datos_estructurados(objetivo_busqueda, texto_web, nombre_fuente):
    """
    Extrae datos estructurados de un texto web basado en el objetivo del usuario.
    """
    prompt = f"""
    Eres un experto en Web Scraping y Minería de Datos.
    
    OBJETIVO: El usuario busca información sobre: "{objetivo_busqueda}".
    FUENTE: "{nombre_fuente}"
    
    CONTENIDO WEB (RAW):
    ---
    {texto_web}
    ---
    
    INSTRUCCIONES CLAVE:
    1. Tu misión es encontrar CUALQUIER información relevante que ayude al usuario, aunque sea parcial o inferida.
    2. NO seas estricto con "coincidencias exactas". Si el usuario busca "iPhone 15 precio" y encuentras una lista de celulares, extrae los iPhone. Si busca "noticias IA", extrae los titulares.
    3. Si el texto es un artículo largo, extrae los puntos clave como si fueran "items".
    4. Si no encuentras una tabla clara, estructura el texto libre en items lógicos.
    
    FORMATO DE RESPUESTA (JSON Array):
    [
        {{
            "item": "Título, Nombre del producto o Concepto clave",
            "detalle": "Descripción, Resumen o Detalles encontrados",
            "valor": "Precio, Fecha, Cantidad o '-' si no aplica",
            "contexto": "Fragmento breve del texto original que valida este dato"
        }},
        ...
    ]
    
    IMPORTANTE:
    - Si encuentras CUALQUIER dato vagamente relacionado, EXTRAELO.
    - Prefiero ruido a silencio. Devuelve datos aunque no estés 100% seguro de que es lo que el usuario quería.
    - Si NO PUEDES extraer una estructura clara, resume los párrafos principales del texto y devuélvelos como items genéricos (ej: item="Resumen", detalle="Texto del párrafo").
    - NUNCA devuelvas una lista vacía si hay texto legible.
    """
    
    try:
        resp = model.generate_content(prompt)
        # Limpieza robusta de JSON
        texto_resp = resp.text.strip()
        if texto_resp.startswith("```json"):
            texto_resp = texto_resp[7:]
        if texto_resp.endswith("```"):
            texto_resp = texto_resp[:-3]
            
        return json.loads(texto_resp)
    except Exception as e:
        print(f"Error IA: {e}")
        # Fallback de emergencia: Si falla el JSON, intentamos devolver algo manual
        return [{
            "item": "Error de Procesamiento IA",
            "detalle": f"La IA leyó el texto pero falló al estructurarlo. Longitud: {len(texto_web)} chars.",
            "valor": "N/A",
            "contexto": str(e)
        }]
