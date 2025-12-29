import requests
from bs4 import BeautifulSoup
import urllib3
import re

# Suprimimos advertencias SSL
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def extraer_contenido_url(url_objetivo):
    """
    Extrae contenido limpio maximizando la información útil para la IA.
    Mantiene estructura básica pero elimina ruido.
    """
    # Rotación de User-Agents más robusta
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Referer": "https://www.google.com/"
    }
    
    try:
        # Timeout más generoso y verify=False
        resp = requests.get(url_objetivo, headers=headers, timeout=15, verify=False)
        
        if resp.status_code == 403:
            return "Error 403: Acceso prohibido (Posible bloqueo Anti-Bot)."
        if resp.status_code != 200:
            return f"Error {resp.status_code}: No disponible."
            
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # 1. Eliminar etiquetas inútiles
        for tag in soup(["script", "style", "nav", "footer", "iframe", "svg", "noscript", "header", "aside", "form"]):
            tag.decompose()
            
        # 2. Convertir tablas y listas a texto estructurado markdown-like para ahorrar tokens
        # (BeautifulSoup get_text hace un buen trabajo si usamos separator)
        
        # 3. Obtener texto preservando saltos de línea para estructura
        texto = soup.get_text(separator='\n', strip=True)
        
        # 4. Limpieza final de líneas vacías excesivas
        lineas = [linea.strip() for linea in texto.splitlines() if linea.strip()]
        texto_limpio = '\n'.join(lineas)
        
        # Limitamos a ~6000 caracteres por sitio para eficiencia en el análisis de múltiples fuentes
        if len(texto_limpio) > 6000:
            return texto_limpio[:6000] + "\n...[Contenido truncado]..."
            
        return texto_limpio
        
    except requests.exceptions.Timeout:
        return "Error: Timeout."
    except Exception as e:
        return f"Error scraping: {str(e)}"
