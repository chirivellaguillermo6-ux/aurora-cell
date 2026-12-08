# Resumen técnico

Aurora Cell es una plataforma local para Windows que se abre en el navegador y organiza el trabajo de investigación por proyecto.

## Componentes descritos en la documentación

- **Hub:** servicio local en Python con API HTTP y sesión. Gestiona documentos, investigación, modelos, automatización delimitada e informes.
- **Interfaz:** HTML, CSS y JavaScript para el Hub; Consola Viva y Workbench tienen superficies propias.
- **Persistencia:** SQLite por instancia para proyectos, versiones, identificadores y eventos.
- **Workbench DEMO:** recorrido de evaluación técnica con su propio almacén y un catálogo acotado de escenarios sintéticos.
- **IA local:** el Hub prepara tareas con referencias seleccionadas y Ollama realiza inferencia local; el operador revisa el contexto y la salida.
- **Modelo y exploración:** CORE conserva el modelo canónico, HELIX actúa como puente, RESEARCH registra estudios formales y LABORATORY reúne trabajo exploratorio.

## Recorrido demostrable

1. Importar un CSV con origen y versión.
2. Registrar pregunta, hipótesis, protocolo y análisis.
3. Revisar y confirmar parámetros de simulación.
4. Comparar dos condiciones con las mismas unidades.
5. Vincular una revisión y generar un informe con referencias.

El recorrido documentado utiliza una tabla sintética y dos ejecuciones de un modelo de circuito RC.

## Integridad y operación

- Servicios enlazados a loopback y controles de sesión y origen.
- Versiones documentales con huellas SHA-256 y metadatos.
- Cifrado opcional por versión con AES-256-GCM y clave protegida mediante DPAPI.
- Copias verificadas y restauración a una instancia separada.
- Exportaciones e informes en formatos como CSV, JSON, Markdown, DOCX y PDF, según el módulo.

## Evidencia y límites

La documentación registra 62 pruebas de Hub/CORE y 32 de Consola, además de pruebas de recuperación, exportación y empaquetado. Quedan pendientes la instalación en otro Windows limpio y la verificación interactiva de voz.

Los datos de demostración son sintéticos. Este resumen no afirma resultados médicos ni validación con usuarios reales.
