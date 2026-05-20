# ================================================================
# PROYECTO: ESP32 + Cloud — UTN INSPT
# ARCHIVO: Dockerfile
# DESCRIPCIÓN: Define cómo construir la imagen Docker
#              que va a correr la API Flask en la VM de Azure.
#              Cada línea es una "capa" de la imagen.
# ================================================================

# -- IMAGEN BASE --
# Partimos de una imagen oficial de Python 3.11 en su variante "slim"
# "slim" = imagen mínima de Debian, sin herramientas extras.
# Pesa mucho menos que la imagen completa — ideal para producción.
# Formato: nombre:tag — el tag define la versión exacta.
FROM python:3.11-slim

# -- DIRECTORIO DE TRABAJO --
# Crea (si no existe) y establece /app como directorio de trabajo
# dentro del container. Todos los comandos siguientes se ejecutan
# relativos a este path. Es convención usar /app.
WORKDIR /app

# -- DEPENDENCIAS --
# Copia SOLO el requirements.txt primero, antes que el resto del código.
# ¿Por qué? Docker cachea cada capa. Si copiamos requirements.txt
# por separado, y el código cambia pero las dependencias no,
# Docker reutiliza la capa del pip install sin reinstalar todo.
# Esto hace los rebuilds mucho más rápidos.
COPY requirements.txt .

# Instala las dependencias Python listadas en requirements.txt
# --no-cache-dir → no guarda cache de pip adentro de la imagen,
#                  reduce el tamaño final del container.
RUN pip install --no-cache-dir -r requirements.txt

# -- CÓDIGO --
# Ahora sí copia todo el contenido de la carpeta actual (servidor/)
# al directorio de trabajo del container (/app).
# El primer punto = origen (tu máquina), segundo punto = destino (/app).
COPY . .

# -- PUERTO --
# Documenta que el container escucha en el puerto 5000.
# EXPOSE no abre el puerto por sí solo — eso lo hace docker run o
# la configuración de Azure. Es principalmente documentación.
EXPOSE 5000

# -- COMANDO DE ARRANQUE --
# Define qué se ejecuta cuando el container inicia.
# Usamos la forma lista (exec form) en lugar de string (shell form)
# porque maneja mejor las señales del sistema operativo (SIGTERM, etc.)
# Es equivalente a correr: python app.py
CMD ["python", "app.py"]
