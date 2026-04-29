# CliNote (Anteriormente WellQ)

**CliNote** es un sistema inteligente de notas clínicas diseñado para automatizar y agilizar el trabajo de los médicos. La plataforma escucha (o recibe) el audio de la sesión con el paciente, lo transcribe usando IA (Speechmatics) y genera documentos estructurados (SOAP, cartas de derivación, resúmenes) utilizando Google Gemini 2.0 Flash.

Este repositorio contiene la arquitectura completa del proyecto, dividida en un backend robusto y una aplicación móvil nativa.

## Estructura del Repositorio

El proyecto se compone de dos carpetas principales:

1. **`clinote_app/` (Frontend - Mobile):**
   - Una aplicación nativa desarrollada en **Flutter** (`flutter_riverpod`, `dio`).
   - Reemplaza a la antigua versión web en React.
   - Cuenta con una interfaz moderna y clínica para listar pacientes, grabar sesiones mediante micrófono y revisar las notas generadas.

2. **`clinote_backend/` (Backend - Servidor API):**
   - Servidor desarrollado en **Python (FastAPI)**.
   - Maneja la autenticación, la carga de audio a Google Cloud Storage, la transcripción con Speechmatics y la generación de notas con Gemini.
   - Sincroniza el estado en tiempo real utilizando **Firebase Firestore**.

*(Nota: La carpeta `wellq` contiene código legacy web que será deprecado próximamente).*

## Requisitos Previos

Para levantar el proyecto completo de manera local, necesitas instalar lo siguiente:

- **Flutter SDK** (Versión 3.19 o superior)
- **Python** (Versión 3.12 o superior)
- **Cuenta de Google Cloud / Firebase** (Para Firestore y Storage)
- **API Keys** de Speechmatics y Google Gemini.

---

## Cómo Correr el Proyecto Localmente

### 1. Configurar y Levantar el Backend (FastAPI)

1. Abre una terminal y navega a la carpeta del backend:
   ```bash
   cd clinote_backend
   ```
2. Crea un entorno virtual e instala las dependencias:
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Configura el entorno:
   - Asegúrate de tener el archivo `.env` configurado. Si no, renombra `.env.example` a `.env` y rellena las claves de `GEMINI_API_KEY` y `SPEECHMATICS_API_KEY`.
   - Debes configurar tus credenciales de Firebase exportando la ruta al archivo JSON:
     ```bash
     export GOOGLE_APPLICATION_CREDENTIALS=/ruta/a/tu/serviceAccountKey.json
     ```
4. Levanta el servidor local:
   ```bash
   python main.py
   ```
   *El servidor estará disponible en `http://localhost:8080`. Puedes ver la documentación interactiva en `http://localhost:8080/docs`.*

### 2. Levantar la Aplicación Móvil (Flutter)

1. Abre una segunda terminal y navega a la carpeta de la app:
   ```bash
   cd clinote_app
   ```
2. Obtén los paquetes de Flutter:
   ```bash
   flutter pub get
   ```
3. Configura las credenciales locales:
   - Abre `clinote_app/lib/services/api_client.dart`.
   - Modifica la constante `_apiKey` si es necesario y asegúrate de que `_baseUrl` apunte correctamente a tu entorno local (`http://10.0.2.2:8080/v1` si usas emulador de Android, o `http://localhost:8080/v1` para iOS).
4. Corre la aplicación:
   ```bash
   flutter run
   ```

---

## Despliegue en Producción

El backend incluye un `Dockerfile` optimizado para ser desplegado en **Google Cloud Run**, y la aplicación móvil puede ser compilada usando `flutter build apk` o `flutter build ipa`.

Para información detallada del backend, consulta el archivo [README.md interno del backend](clinote_backend/README.md).
