from duckduckgo_search import DDGS

def buscar_en_la_web(tema_usuario, max_resultados=5):
    """
    Busca sin restricciones estrictas para asegurar resultados.
    """
    print(f"🔎 Buscando en la web: '{tema_usuario}'")
    resultados = []
    
    try:
        with DDGS() as ddgs:
            # Quitamos region y time limit para obtener MÁS resultados globales
            busqueda = ddgs.text(
                keywords=tema_usuario, 
                max_results=max_resultados
            )
            
            # Convertimos el generador a lista inmediatamente para verificar contenido
            lista_busqueda = list(busqueda)
            
            if not lista_busqueda:
                print("⚠️ DuckDuckGo no devolvió resultados. Intentando búsqueda simple...")
                # Intento de respaldo simple si falla el primero (opcional, dependiendo de la librería)
                
            for r in lista_busqueda:
                print(f"   found: {r.get('title', 'Sin titulo')[:20]}")
                resultados.append({
                    "titulo": r.get('title', 'Sin Título'),
                    "url": r.get('href', '#'),
                    "resumen_busqueda": r.get('body', '')
                })
                
        print(f"✅ Se encontraron {len(resultados)} fuentes.")
        return resultados
        
    except Exception as e:
        print(f"❌ Error CRÍTICO buscando en la web: {e}")
        # Retornamos lista vacía pero imprimimos el error para verlo en consola
        return []