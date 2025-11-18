# Dashboard de Analíticas de Instagram

Este proyecto es una aplicación web completa que proporciona analíticas detalladas para una cuenta de Instagram. Los usuarios pueden iniciar sesión de forma segura utilizando su cuenta de Instagram (a través de Facebook) para ver un dashboard con sus métricas clave, incluyendo el crecimiento de seguidores, la tasa de engagement y el rendimiento de las publicaciones.

La aplicación cuenta con un tema oscuro inspirado en la interfaz de Instagram y muestra un aviso de copyright de **zenlukxs**.

## Características

- **Autenticación Segura:** Inicio de sesión con Instagram a través del flujo OAuth 2.0 de la API Graph de Facebook.
- **Dashboard de Métricas Clave (KPIs):**
  - Total de Seguidores
  - Tasa de Engagement
  - Promedio de Likes
  - Promedio de Comentarios
- **Gráficos Interactivos:**
  - Crecimiento de seguidores en los últimos 30 días.
  - Publicaciones con mejor rendimiento (likes y comentarios).
- **Recomendaciones Simples:** Consejos generados a partir de las métricas para mejorar el engagement.
- **Diseño Moderno:** Tema oscuro inspirado en Instagram.
- **Listo para Despliegue:** Configurado con Gunicorn y un Procfile para un despliegue sencillo en plataformas como Heroku.

## Cómo Empezar

Sigue estos pasos para configurar y ejecutar la aplicación en tu propia máquina.

### Prerrequisitos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### 1. Clona y Prepara el Proyecto

Primero, obtén el código y navega a la carpeta del proyecto.

### 2. Configura tus Credenciales de la API

Para que la aplicación se conecte a Instagram, necesitas credenciales de la API de Facebook for Developers.

- **Crea una Aplicación de Facebook:** Ve a [Facebook for Developers](https://developers.facebook.com/), crea una nueva aplicación y añade el producto "Inicio de sesión con Facebook".
- **Obtén tus Credenciales:** Necesitarás tu **App ID** y tu **App Secret**.
- **Configura el Archivo `.env`:**
  - Renombra el archivo `backend/.env.example` a `backend/.env` (si existe) o crea uno nuevo.
  - Abre `backend/.env` y rellena tus credenciales:
    ```
    INSTAGRAM_APP_ID=TU_APP_ID
    INSTAGRAM_APP_SECRET=TU_APP_SECRET
    ```
- **Configura la URL de Redirección:**
  - En la configuración de tu aplicación de Facebook, en "Inicio de sesión con Facebook > Configuración", añade la siguiente URL a "URI de redireccionamiento de OAuth válidos":
    - Para desarrollo local: `http://127.0.0.1:5001/callback`

### 3. Instala las Dependencias

Abre tu terminal en la raíz del proyecto e instala todas las librerías necesarias:

```bash
pip install -r requirements.txt
```

### 4. Ejecuta la Aplicación (Localmente)

Una vez instaladas las dependencias, puedes iniciar el servidor:

```bash
python backend/app.py
```

Abre tu navegador y ve a `http://127.0.0.1:5001`. Deberías ver la página de inicio de sesión.

## Despliegue en la Nube

Esta aplicación está lista para ser desplegada en cualquier servicio de hosting que soporte aplicaciones de Python (como Heroku, Render, etc.).

### Guía General para el Despliegue

1.  **Sube tu Código:** Sube el código a un repositorio de GitHub.
2.  **Crea una Aplicación en tu Hosting:** En tu plataforma de hosting (ej. Heroku), crea una nueva aplicación y conéctala a tu repositorio de GitHub.
3.  **Configura las Variables de Entorno:**
    - En el panel de configuración de tu aplicación de hosting, busca la sección de "Variables de Entorno" o "Config Vars".
    - Añade las mismas variables que en tu archivo `.env`:
      - `INSTAGRAM_APP_ID`
      - `INSTAGRAM_APP_SECRET`
4.  **Actualiza la URL de Redirección:**
    - Tu servicio de hosting te dará una URL pública para tu aplicación (ej. `https://tu-app.herokuapp.com`).
    - Vuelve a la configuración de tu aplicación de Facebook y añade la nueva URL de redirección a la lista de URIs válidos: `https://tu-app.herokuapp.com/callback`.
5.  **Despliega:**
    - Activa el despliegue desde la rama principal de tu repositorio. La plataforma leerá el `Procfile` y el `requirements.txt` para instalar y ejecutar la aplicación automáticamente.

---

© 2025 zenlukxs. Todos los derechos reservados.
