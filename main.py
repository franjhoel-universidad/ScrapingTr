from fastapi import FastAPI, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import uvicorn
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

# IMPORTAMOS MODULOS
from searcher import buscar_en_la_web
from scraper import extraer_contenido_url
from ia_brain import extraer_datos_estructurados, planificar_busqueda, generar_resumen_consolidado, responder_chat_contexto
from fastapi.responses import JSONResponse

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# Variables globales para contexto (Demo Single User)
resultados_busqueda_global = []
contexto_analisis_actual = ""
historial_chat_actual = []

@app.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    return templates.TemplateResponse("search.html", {"request": request})

@app.post("/buscar", response_class=HTMLResponse)
def realizar_busqueda(request: Request, query: str = Form(...)):
    global resultados_busqueda_global, contexto_analisis_actual, historial_chat_actual
    
    # Reset contexto
    contexto_analisis_actual = ""
    historial_chat_actual = []
    
    print(f"==========================================")
    print(f"🔎 NUEVA BÚSQUEDA: {query}")
    
    # 1. PLANIFICACIÓN DE BÚSQUEDA CON IA
    print("🧠 IA Generando variaciones de búsqueda...")
    variaciones = planificar_busqueda(query)
    
    queries_a_ejecutar = [query]
    for v in variaciones:
        if v.lower() != query.lower():
            queries_a_ejecutar.append(v)
    queries_a_ejecutar = queries_a_ejecutar[:3]

    urls_candidatas = []
    seen_urls = set()
    
    # 2. EJECUCIÓN DE BÚSQUEDAS
    for q in queries_a_ejecutar:
        print(f"   🚀 Buscando: '{q}'")
        try:
            res = buscar_en_la_web(q, max_resultados=10)
            if res:
                for r in res:
                    url = r.get('url')
                    if url and url not in seen_urls:
                        urls_candidatas.append(r)
                        seen_urls.add(url)
        except Exception as e:
            print(f"   ⚠️ Error en búsqueda '{q}': {e}")
            continue

    resultados_finales = urls_candidatas[:30]
    resultados_busqueda_global = resultados_finales
    
    print(f"✅ Total resultados únicos: {len(resultados_finales)}")
    
    # 3. ANÁLISIS AUTOMÁTICO DE LOS TOP 5 RESULTADOS
    print("🤖 Iniciando Análisis Profundo de los Top 5...")
    top_5 = resultados_finales[:5]
    contenidos_extraidos = []
    
    with ThreadPoolExecutor(max_workers=5) as executor:
        futuros = {executor.submit(extraer_contenido_url, item['url']): item for item in top_5}
        for future in as_completed(futuros):
            try:
                contenido = future.result()
                if len(contenido) > 200: # Filtro básico de calidad
                    contenidos_extraidos.append(contenido)
            except Exception as e:
                print(f"   ❌ Error scrapeando: {e}")

    # Guardamos contexto para el chat
    contexto_analisis_actual = "\n\n".join(contenidos_extraidos)
    
    # Generamos resumen con IA
    analisis_ia = {
        "clasificacion": "Pendiente",
        "resumen": "No se pudo generar análisis.",
        "puntos_clave": []
    }
    
    if contenidos_extraidos:
        print("🧠 Generando Resumen Ejecutivo...")
        analisis_ia = generar_resumen_consolidado(contenidos_extraidos, query)
    
    print(f"==========================================")

    return templates.TemplateResponse("results.html", {
        "request": request,
        "query": query,
        "resultados": resultados_finales,
        "total": len(resultados_finales),
        "analisis": analisis_ia
    })

@app.post("/chat")
async def chat_endpoint(request: Request):
    global historial_chat_actual, contexto_analisis_actual
    
    data = await request.json()
    mensaje_usuario = data.get("mensaje")
    
    if not contexto_analisis_actual:
        return JSONResponse({"respuesta": "No hay contexto de búsqueda activo. Realiza una búsqueda primero."})
        
    print(f"💬 Chat User: {mensaje_usuario}")
    
    respuesta_ia = responder_chat_contexto(historial_chat_actual, contexto_analisis_actual, mensaje_usuario)
    
    # Actualizar historial
    historial_chat_actual.append(f"Usuario: {mensaje_usuario}")
    historial_chat_actual.append(f"IA: {respuesta_ia}")
    
    return JSONResponse({"respuesta": respuesta_ia})

@app.get("/health")
def health_check():
    return {"status": "ok"}


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
