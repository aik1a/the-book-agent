# The Book Agent

## Instalar como skill de Codex

El repositorio completo es una skill autónoma. Con Git y Python 3.12 disponibles, ejecuta en macOS o Linux

```sh
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/aik1a/the-book-agent.git "$HOME/.agents/skills/the-book-agent"
```

Abre una sesión nueva de Codex y escribe **$the-book-agent busca El mapa del viento**.
Después prueba **Muéstrame la segunda** y **Genera esa edición en EPUB**.
Para actualizar, ejecuta `git -C "$HOME/.agents/skills/the-book-agent" pull --ff-only`.

Otros agentes compatibles pueden cargar [SKILL.md](SKILL.md) desde la raíz del clon. Conserva los archivos Python junto a él. La instalación local no conecta automáticamente ChatGPT en el iPhone.

### Interfaz para agentes

Desde el clon, cada comando devuelve JSON por la salida estándar.

```sh
python3 book.py search -- "Luz Bruma"
python3 book.py show 2023
python3 book.py export 2023 --output-dir .
```

El año identifica cada muestra en este catálogo fijo. Cada exportación inicia una simulación independiente. El identificador público no concede acceso a contenido privado. La copia local permanece en disco.

## Demo interactiva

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

## Modos de consulta

El operador elige `BOOK_MODE` en el entorno del proceso antes de iniciar el agente.
El ejemplo de exportación anterior corresponde a `mock`.

| Modo | Destino | Operaciones |
|---|---|---|
| `mock` (predeterminado) | Muestras locales, sin red | search, show, export |
| `tor` | `BOOK_ONION_HOST` con nombre v3 completo, sin esquema ni ruta | search, show |
| `direct` | `BOOK_HTTPS_HOST` con dominio HTTPS público, sin esquema ni ruta | search, show |

Para red y pruebas de integración usa curl 8.4+ con SOCKS5. Verifica por un canal independiente la titularidad del destino y el permiso de consulta antes de configurarlo. El checksum v3 detecta errores de escritura, no identifica al editor. No se incluye un proveedor preconfigurado.

Ejemplo con la variable BOOK_ONION_HOST ya configurada y un servicio Tor de confianza escuchando en 127.0.0.1:9050 en el mismo entorno de ejecución

```sh
export BOOK_MODE=tor
python3 book.py search -- "Luz Bruma"
python3 book.py show a
```

Tor recibe el nombre mediante SOCKS5 y accede al puerto 80 del servicio onion. La conexión onion protege el transporte. El programa no instala Tor ni puede certificar que el proxy local sea Tor. Para aislamiento efectivo, restringe la salida del proceso al proxy mediante infraestructura externa. Direct usa HTTPS con IPv4 pública fijada y expone la IP de salida al proveedor.

### Contrato de catálogo

Cada operación solicita únicamente `/catalog.json` (HTTP 200, UTF-8, máximo 64 KiB). Se filtran hasta cinco resultados localmente. La consulta puede quedar visible en los argumentos del proceso local. Ejemplo de respuesta

```json
[{"id":"a","title":"Bosque","author":"Luz","edition":"Sur","year":2023,"language":"es","format":"EPUB","bytes":100}]
```

Sin redirecciones, cookies, autenticación, reintentos ni cambio automático de ruta. Solo se admite este esquema de metadatos. No se procesan páginas HTML ni se descargan libros externos. La prueba de integración usa curl y un servidor SOCKS simulado de bucle local, sin contactar la red Tor.
