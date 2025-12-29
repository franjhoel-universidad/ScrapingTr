# Usamos una imagen de Python ligera
FROM python:3.12-slim

# Evitar que Python genere archivos .pyc y habilitar logs en tiempo real
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Directorio de trabajo
WORKDIR /app

# Instalamos dependencias del sistema necesarias (si las hubiera, por ahora solo build-essential si BS4 lo requiere para lxml)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copiamos solo requirements primero para aprovechar el cache de Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiamos el resto del código
COPY . .

# Exponemos el puerto (el valor real vendrá de la variable de entorno PORT en AWS)
EXPOSE 8000

# Comando para arrancar la aplicación
# Usamos uvicorn directamente para producción
CMD ["python", "main.py"]
