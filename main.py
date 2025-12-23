from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import uvicorn
from datetime import datetime

# IMPORTAMOS MODULOS
from searcher import buscar_en_la_web
from scraper import extraer_contenido_url
from ia_brain import investigar_contenido

app = FastAPI()
templates = Jinja2Templates(directory="templates")
historial_investigacion = []

@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return templates.TemplateResponse("home.html", {
        "request": request, 
        "resultados": historial_investigacion
    })

@app.post("/investigar")
def investigar(request: Request, tema: str = Form(...)):
    global historial_investigacion
    
    start_time = datetime.now()
    print(f"==========================================")
    print(f"🕵️  NUEVA INVESTIGACIÓN: {tema}")
    
    # 1. BÚSQUEDA ROBUSTA
    urls_candidatas = buscar_en_la_web(tema, max_resultados=5)
    
    reporte_final = []
    
    if not urls_candidatas:
        print("❌ NO SE ENCONTRARON URLS.")
        # Agregamos un item de error visible en la UI
        reporte_final.append({
            "fuente": "Error de Búsqueda",
            "url": "#",
            "puntos": ["No se encontraron resultados en DuckDuckGo", "Intenta otro término"],
            "conclusion": "Búsqueda fallida",
            "status": "error"
        })
    else:
        # 2. PROCESAMIENTO
        for i, fuente in enumerate(urls_candidatas):
            print(f"   [{i+1}/{len(urls_candidatas)}] Procesando: {fuente['titulo'][:40]}...")
            
            # Scraper (Intenta leer)
            contenido_raw = extraer_contenido_url(fuente['url'])
            
            es_error_scraping = "Error" in contenido_raw[:20] # Detectar fallo simple
            
            # IA Analista (Intenta pensar)
            if len(contenido_raw) > 100 and not es_error_scraping:
                analisis = investigar_contenido(tema, contenido_raw, fuente['titulo'])
            else:
                # Fallback si el scraping falló
                analisis = {
                    "puntos_clave": ["No se pudo extraer texto legible", "Web protegida o vacía"],
                    "conclusion_corta": "Acceso denegado a la fuente"
                }

            # --- CAMBIO CRÍTICO: AGREGAMOS SIEMPRE, SIN FILTROS ---
            reporte_final.append({
                "fuente": fuente['titulo'],
                "url": fuente['url'],
                "puntos": analisis.get('puntos_clave', []),
                "conclusion": analisis.get('conclusion_corta', 'Sin conclusión'),
                "status": "ok" if not es_error_scraping else "warning"
            })
    
    # Guardamos en memoria
    historial_investigacion = reporte_final
    print(f"✅ Proceso finalizado. Mostrando {len(reporte_final)} tarjetas.")
    print(f"==========================================")

    return templates.TemplateResponse("home.html", {
        "request": request,
        "resultados": historial_investigacion,
        "tema_buscado": tema
    })

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)