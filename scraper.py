import requests
from bs4 import BeautifulSoup
import urllib3

# Suprimimos advertencias SSL si decidimos usar verify=False (opcional para robustez)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def extraer_contenido_url(url_objetivo):
    """
    Intento robusto de leer una web.
    """
    # Header de navegador real para evitar bloqueos 403
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Referer": "https://www.google.com/"
    }
    
    try:
        # verify=False ayuda si hay problemas de certificados SSL, común en desarrollo local
        resp = requests.get(url_objetivo, headers=headers, timeout=6, verify=False)
        
        if resp.status_code == 403:
            return "Error 403: Acceso prohibido por el sitio (Anti-Bot)."
        if resp.status_code != 200:
            return f"Error {resp.status_code}: Página no disponible."
            
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        # Eliminar basura
        for tag in soup(["script", "style", "nav", "footer", "iframe", "svg"]):
            tag.decompose()
            
        texto = soup.get_text(separator=' ')
        # Limpiar espacios en blanco masivos
        texto_limpio = ' '.join(texto.split())
        
        return texto_limpio[:4000] # Mandamos un chunk generoso
        
    except requests.exceptions.Timeout:
        return "Error: Tiempo de espera agotado (Timeout)."
    except Exception as e:
        return f"Error leyendo web: {str(e)}"