
# 🧠 AI-Powered Intelligent Search & Scraping Agent

> **Sistema Avanzado de Investigación Web Automatizada asistido por LLM (Google Gemini).**

Este proyecto implementa una arquitectura de software inteligente capaz de realizar investigaciones autónomas en la web. A diferencia de los scrapers tradicionales estáticos, este sistema actúa como un **Agente de Búsqueda**: localiza fuentes relevantes en tiempo real, extrae su contenido de forma robusta y utiliza Modelos de Lenguaje (LLM) para sintetizar, limpiar y estructurar la información para el usuario.

## 🚀 Logros y Funcionalidades Implementadas

El sistema ha superado la etapa de extracción básica (ETL), alcanzando un nivel de **Agente Inteligente de OSINT** (Open Source Intelligence).

### 1. Motor de Búsqueda Autónomo
*   Integración con **DuckDuckGo Search** para localizar URLs relevantes dinámicamente basadas en temas, no en enlaces harcodeados.
*   Capacidad de filtrado y recuperación de múltiples fuentes en tiempo real.

### 2. Scraping Robusto y Universal
*   Implementación de un **Scraper Generalista** capaz de leer estructuras HTML arbitrarias.
*   Manejo avanzado de cabeceras HTTP (`User-Agent` rotativos) para evitar bloqueos y errores 403.
*   Limpieza de DOM (eliminación de scripts, estilos y publicidad) previa al análisis.

### 3. Inteligencia Artificial Cognitiva (LLM)
*   Integración con **Google Gemini 1.5 Flash** vía API.
*   **Análisis Semántico:** El sistema no solo "copia y pega", sino que "lee y entiende".
*   Capacidad para determinar la relevancia de una fuente, extraer puntos clave y generar conclusiones sintéticas.
*   Salidas estructuradas en formato JSON estricto para su visualización.

### 4. Arquitectura Backend Escalable
*   Desarrollado con **FastAPI** (Python) para alto rendimiento y manejo asíncrono.
*   Diseño modular separando la lógica de Búsqueda (`Searcher`), Extracción (`Scraper`) y Razonamiento (`IA Brain`).
*   Interfaz Web Interactiva renderizada con Jinja2 y Bootstrap 5.

---

## 🛠️ Stack Tecnológico

*   **Lenguaje:** Python 3.10+
*   **Core Framework:** FastAPI + Uvicorn
*   **Inteligencia Artificial:** Google Generative AI (Gemini)
*   **Search Engine:** DuckDuckGo Search API
*   **Web Scraping:** BeautifulSoup4, Requests, Urllib3
*   **Frontend:** HTML5, Jinja2 Templates, Bootstrap 5 (Responsive)
*   **Gestión de Entorno:** Python-dotenv

---

## 📋 Pre-requisitos

1.  Python instalado (v3.9 o superior).
2.  Una **API KEY de Google Gemini** (Google AI Studio).
3.  Git instalado.

---

## ⚙️ Instalación y Despliegue Local

Sigue estos pasos para levantar el sistema en tu máquina local:

### 1. Clonar el Repositorio
```bash
git clone https://github.com/TU_USUARIO/TU_REPO.git
cd TU_REPO
```

### 2. Crear Entorno Virtual (Recomendado)
```bash
python -m venv venv
# En Windows:
venv\Scripts\activate
# En Mac/Linux:
source venv/bin/activate
```

### 3. Instalar Dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar Variables de Entorno
Crea un archivo llamado `.env` en la raíz del proyecto y agrega tu clave de API:
```env
GEMINI_API_KEY=Tu_Clave_De_Gemini_Aqui
```

### 5. Ejecutar el Servidor
```bash
uvicorn main:app --reload
```

Accede al dashboard en tu navegador: `http://127.0.0.1:8000`

---

## 📖 Uso del Sistema

1.  **Ingresar Tema:** En la pantalla principal, introduce cualquier tema de interés (ej: *"Impacto de la IA en la medicina 2025"*, *"Precio del Bitcoin hoy"*).
2.  **Procesamiento:** El sistema realizará las siguientes acciones automáticamente:
    *   Búsqueda de URLs candidatas.
    *   Navegación y extracción de texto de cada web.
    *   Envío de datos al LLM para su análisis.
3.  **Resultados:** Se mostrarán tarjetas informativas con:
    *   Fuente y enlace original.
    *   Conclusión generada por IA.
    *   Puntos clave resumidos.
    *   Estado de relevancia.

---

## 🔮 Roadmap y Próximos Pasos

El proyecto está diseñado para ser escalado. Las siguientes fases incluyen:

*   **Fase 3 (En progreso):** Despliegue en Amazon Web Services (AWS) usando Docker containers.
*   **Fase 4:** Desarrollo de cliente nativo Android (Kotlin/Jetpack Compose) para consumo de la API REST creada.

---

## ⚖️ Aviso Legal y Ético

Este software ha sido desarrollado con fines académicos y de ingeniería. 
*   Respeta las políticas de `robots.txt` estándar.
*   Utiliza motores de búsqueda públicos.
*   No almacena datos personales de manera persistente.
*   Se recomienda su uso responsable bajo los lineamientos de Web Scraping ético.
