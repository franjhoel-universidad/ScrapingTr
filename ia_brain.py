import os
import google.generativeai as genai
from dotenv import load_dotenv
import json

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-2.5-flash')

def investigar_contenido(tema_usuario, texto_web, nombre_fuente):
    """
    Toma un texto largo de una web y le pregunta si sirve para el tema del usuario.
    """
    prompt = f"""
    Eres un Investigador Digital. El usuario busca sobre: "{tema_usuario}".
    Acabamos de leer la web: "{nombre_fuente}".
    El contenido extraído es este:
    ---
    {texto_web}
    ---
    
    Tarea:
    1. Si la web NO tiene nada que ver o es un error (403/bloqueo), devuelve JSON con "relevante": false.
    2. Si tiene info útil, resume los 3 puntos clave RELACIONADOS AL TEMA.
    
    Responde SOLO JSON:
    {{
        "relevante": true/false,
        "puntos_clave": ["Dato 1", "Dato 2"...],
        "conclusion_corta": "Breve opinión de 1 linea"
    }}
    """
    
    try:
        resp = model.generate_content(prompt)
        limpio = resp.text.replace("```json", "").replace("```", "").strip()
        return json.loads(limpio)
    except:
        return {"relevante": False, "puntos_clave": [], "conclusion_corta": "Error IA"}