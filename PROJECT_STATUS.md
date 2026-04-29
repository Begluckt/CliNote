# Estado del Proyecto: CliNote

**Fecha de Actualización:** 29 de Abril, 2026

## ¿Qué se ha completado?

1. **Migración a Móvil (Flutter):** 
   - Se descartó el uso del frontend en Next.js (web) y se creó exitosamente un proyecto nativo en Flutter (`clinote_app`).
   - Se implementaron los flujos principales de pantallas (Listado de Pacientes, Grabación con animaciones, Escucha de Firebase para procesamiento, Revisión de Notas y Envío).
   - Se configuraron los *Providers* (Riverpod) y los servicios de API (Dio) alineados con las rutas del backend en Python.

2. **Adaptación del Backend:**
   - Se movió el backend de Python a una carpeta dedicada (`clinote_backend`).
   - Se purgó el nombre "WellQ" y se reemplazó por completo por la marca **CliNote** en código, rutas, descripciones y variables de entorno.
   - Se configuró el archivo base `.env`.

---

## Tareas Pendientes para la Siguiente Sesión

Para que el proyecto pase de "estructuralmente completo" a "100% funcional y probado", faltan los siguientes pasos:

### 1. Inserción de Credenciales Reales (Backend)
- Faltan las llaves de la API en `clinote_backend/.env`:
  - `GEMINI_API_KEY`
  - `SPEECHMATICS_API_KEY`
- Falta configurar el archivo de credenciales de Firebase para que el servidor pueda sincronizar los estados (es decir, el archivo `serviceAccountKey.json`).

### 2. Prueba de Humo (End-to-End Test)
- Una vez estén las llaves, es necesario levantar el servidor Python localmente (`python main.py`) y la aplicación Flutter (`flutter run`).
- **Prueba a ejecutar:** Grabar 10 segundos de audio falso -> Subir -> Verificar que Speechmatics transcribe -> Verificar que Gemini genera el SOAP -> Verificar que aparece en la UI de Flutter para revisar.

### 3. Ajuste Fino en Flutter (Autenticación y Seguridad)
- Actualmente la app entra directo a la pantalla de "Pacientes". Para un entorno clínico, debemos conectar un flujo de inicio de sesión real (Login) en Flutter antes de entrar al Dashboard.
- Conectar Firebase Initialization (`Firebase.initializeApp()`) oficialmente en `main.dart` una vez el proyecto Firebase de CliNote exista.

### 4. Limpieza Final
- Eliminar por completo la carpeta heredada (`wellq` o `clinote_web_legacy`) para evitar confusiones de código en el futuro y aligerar el repositorio.
