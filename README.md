# The Book Agent

Primera prueba local del recorrido de selección de una edición. Python 3.12, sin dependencias, cuentas ni conexión al catálogo.

```sh
python -m unittest -v
python demo.py
```

Elige **2** para guardar `muestra-2.epub` en el directorio actual. La demo evita sobrescribir archivos. La muestra es un microrrelato original de prueba. Comprueba que aparece *El mapa del viento · Bosque (2023)* y una hoja con forma de brújula.

## Qué se prueba

- Búsqueda por título o autor sobre tres fichas ficticias en español. Cada resultado contiene los datos de la edición y una referencia temporal.
- Solicitud por referencia de la lista elegida. Repetirla devuelve el mismo identificador de entrega sin ampliar el plazo de diez minutos.
- Entrega en memoria. GET y HEAD simulan vistas previas sin datos. Solo un POST del propietario puede obtener la copia, incluso con llamadas concurrentes. Las entradas vencidas se purgan en la siguiente operación.
- GitHub Actions ejecuta las pruebas con datos sintéticos. No se guardan las copias en el repositorio.

## Límites del ensayo

Las identidades y los métodos HTTP son simulados. No hay servidor ni autenticación real. El llamador debe derivar la identidad de una sesión verificada antes de usar este modelo fuera de las pruebas. El estado solo vive en un proceso. No usar para archivos externos ni solicitudes personales.

La aceptación móvil requiere una entrega autenticada desde el chat, guardar la segunda edición en Archivos y abrirla en modo avión una vez vencido el enlace. Las pruebas locales de estructura ZIP y XML no certifican compatibilidad con un lector ni completan esa aceptación.
