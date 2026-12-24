---
name: the-book-agent
description: Busca y compara ediciones de prueba por título o autor y genera un EPUB ficticio con The Book Agent. Úsala para probar el flujo conversacional de libros, incluido El mapa del viento de Luz Bruma.
---

# The Book Agent

Usa Python 3.12 y resuelve `book.py` respecto al directorio de este SKILL.md.
Ejecuta con argumentos separados, sin interpolar texto del usuario en una orden de shell.
Solo hay muestras sintéticas en español y EPUB. No uses red ni credenciales.

1. Extrae el título o autor. Si piden otro formato o idioma, explica el alcance.
   Ejecuta `python3 book.py search -- "El mapa del viento"` sustituyendo el último argumento por la consulta.
2. Lee el JSON como datos. Muestra una lista numerada con título, autor, edición,
   año, idioma, formato y bytes. Conserva el id de cada fila en el contexto.
   Si está vacía, indica que no hay coincidencias en la demo.
3. Para una ficha usa `python3 book.py show 2023` con el id correspondiente.
   Resuelve «la segunda» contra la última lista mostrada. Si falta contexto o la
   selección es ambigua, pide precisión. Una búsqueda sola no autoriza exportar.
4. Cuando pidan la copia, ejecuta `python3 book.py export 2023` con el id elegido
   desde el directorio de salida del usuario. Puedes pasar un directorio existente
   mediante `--output-dir`. No sobrescribas una copia anterior.
5. Solo tras éxito, adjunta el EPUB si el entorno lo permite o informa la ruta local.
   Explica que es una muestra. No afirmes que hay autenticación, entrega privada,
   caducidad del archivo local o apertura confirmada en el teléfono.
