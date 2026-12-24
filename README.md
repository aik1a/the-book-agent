# The Book Agent

The Book Agent permite buscar ediciones, comparar sus fichas y generar un EPUB de prueba desde un agente compatible. La instalación local funciona sin cuentas. Los modos de red solo consultan metadatos de catálogos autorizados que cumplan el [contrato de catálogo](#contrato-de-catálogo).

| Opción | Para quién | Disponibilidad |
|---|---|---|
| [Instalar la skill](#instalar-como-skill-de-codex) | Usuarios de Codex y agentes compatibles | Disponible con Git y Python 3.12 |
| Deploy with Vercel | Quien prefiera configurar su propia instancia desde el navegador | [Propuesta](#despliegue-previsto-en-vercel) |
| Docker | Quien administre su propio servidor | Previsto para v0.2.0 |

[Distribución autogestionada](#distribución-autogestionada) · [Privacidad](#privacidad-y-seguridad) · [Hoja de ruta](#hoja-de-ruta) · [Licencia](#licencia)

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

Las identidades y los métodos HTTP son simulados. La demo interactiva no usa servidor ni autenticación real. El llamador debe derivar la identidad de una sesión verificada antes de usar este modelo fuera de las pruebas. El estado solo vive en un proceso. No usar para archivos externos ni solicitudes personales.

La aceptación móvil requiere una entrega autenticada desde el chat, guardar la segunda edición en Archivos y abrirla en modo avión una vez vencido el enlace. Las pruebas locales de estructura ZIP y XML no certifican compatibilidad con un lector ni completan esa aceptación.

## Función de prueba para Vercel

La función Python de [api/books.py](api/books.py) expone un ensayo HTTP independiente de la configuración de red de la CLI. Solo usa muestras públicas. No requiere ni lee credenciales de catálogo. No configures secretos para esta prueba.

Un servidor local de desarrollo se puede iniciar desde la raíz con Python 3.12.

```sh
python3 -c 'from http.server import HTTPServer; from api.books import handler; HTTPServer(("127.0.0.1", 8080), handler).serve_forever()'
```

En otra terminal, usa un directorio vacío para guardar la muestra.

```sh
url=http://127.0.0.1:8080/api/books
curl -fsS "$url"
curl -fsS "$url" --json '{"operation":"search","query":"Luz Bruma"}'
curl -fsS "$url" --json '{"operation":"show","id":"2023"}'
curl -fsS "$url" --json '{"operation":"export","id":"2023"}' -o muestra.epub
```

La API acepta hasta 2048 bytes de JSON. Cada petición crea un estado nuevo. Las muestras se pueden volver a generar por ID. No hay autenticación ni garantía de uso único entre llamadas HTTP. Antes de habilitar contenido privado hacen falta identidad verificada, almacenamiento de entregas con consumo atómico y límites de solicitudes. El ensayo local no valida el runtime remoto.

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

## Distribución autogestionada

El modelo propuesto es **BYOC** (*Bring Your Own Credentials*). Aikia mantiene el código y publica actualizaciones. Cada persona controla su instalación, los permisos de acceso, las cuentas que utiliza y los posibles costes. La instalación local puede funcionar sin Vercel.

```mermaid
flowchart TD
    R[Repositorio público de Aikia] -->|Código| A[Instalación de Ana]
    R -->|Código| B[Instalación de Bruno]
    A --> VA[Proyecto Vercel de Ana]
    B --> VB[Proyecto Vercel de Bruno]
    VA --> SA[Secretos de Ana]
    VB --> SB[Secretos de Bruno]
```

### Despliegue previsto en Vercel

El botón **Deploy with Vercel** se añadirá cuando exista una API autenticada y se haya probado el despliegue. El recorrido previsto es el siguiente.

1. Abrir el botón desde una versión revisada del repositorio.
2. Autorizar Vercel en el espacio propio y revisar permisos, cuotas y costes antes de crear el proyecto.
3. Empezar en modo `mock`. Configurar las variables en el proyecto personal.
4. Conectar el agente al servicio de esa instalación mediante un cliente compatible y verificar la identidad del solicitante.
5. Buscar *El mapa del viento*, elegir la segunda edición y comprobar que otra identidad no pueda obtener la copia.

Vercel Sandbox y Tor en la nube siguen pendientes de validación. El objetivo es operar dentro de las cuotas gratuitas, sin activar planes de pago automáticamente.

### Configuración por instalación

El programa actual lee `BOOK_MODE`, `BOOK_HTTPS_HOST` y `BOOK_ONION_HOST` del entorno. Consulta los [modos de consulta](#modos-de-consulta) para elegir el destino. El resto de esta **plantilla propuesta** aún no activa autenticación, caducidad configurable ni preferencias de idioma. El programa no carga archivos `.env` automáticamente.

```dotenv
BOOK_MODE=mock
BOOK_HTTPS_HOST=
BOOK_ONION_HOST=
BOOK_AUTH_MODE=guest
BOOK_ACCOUNT_EMAIL=
BOOK_ACCOUNT_PASSWORD=
BOOK_SESSION_TTL=600
BOOK_LANGUAGE=es
```

Cuando el proveedor permita el acceso automatizado, se priorizará `guest`. La alternativa `dedicated` usará una cuenta exclusiva y recuperable de cada instalación. Si el correo se consulta por Tor, comprueba que reciba mensajes de verificación y recuperación del proveedor.

### Privacidad y seguridad

- Mantén las credenciales fuera del repositorio, el chat, los argumentos de comandos y los registros. Deja los campos de cuenta vacíos mientras uses la demo.
- Para el futuro servicio remoto, configura correo y contraseña como **Sensitive** en las variables de entorno de tu proyecto Vercel. Limita su alcance al entorno necesario. El código en ejecución puede leerlas. Revisa los cambios antes de desplegarlos con secretos reales.
- El diseño excluye una base central de usuarios, telemetría predeterminada y almacenamiento permanente de búsquedas. Revisa también los registros de tu agente y alojamiento.
- Cada instalación deberá aislar sus sesiones, eliminar cookies al finalizar y detenerse ante cuotas, CAPTCHA o bloqueos. No compartas cuentas entre instalaciones ni las alternes para eludir límites.
- La entrega remota deberá verificar el archivo y la identidad del destinatario antes de permitir una descarga de un solo uso durante diez minutos. Tor no garantiza anonimato al iniciar sesión.

### Compatibilidad prevista

| Cliente | Integración | Estado |
|---|---|---|
| Codex | Skill local con `SKILL.md` | Disponible |
| Claude Code | Skill local | Pendiente de probar |
| ChatGPT y Cursor | Servidor MCP con búsqueda, ficha y descarga autorizada | Pendiente de implementar y validar por cliente |
| OpenClaw | Skill o adaptador | Pendiente de validar |
| Servidor propio | Contenedor Docker | Pendiente |
| iPhone | Agente conectado al servicio privado | Pendiente de prueba completa |

## Hoja de ruta

**v0.2.0** es una propuesta de distribución. Las prioridades son automatizar la instalación, validar la configuración segura, preparar Docker y documentar pruebas reproducibles. El despliegue remoto dependerá de validar la autenticación, el aislamiento y los costes. Las versiones publicadas deberán identificar el commit y los cambios para que cada operador pueda revisarlos antes de actualizar.

Estructura prevista, sujeta a cambios. Los comandos de instalación actuales siguen usando los archivos Python de la raíz.

```text
the-book-agent/
├── SKILL.md
├── README.md
├── SECURITY.md
├── LICENSE
├── .env.example
├── Dockerfile
├── api/
├── core/
├── providers/
├── security/
├── tests/
├── docs/
│   ├── installation.md
│   ├── configuration.md
│   └── privacy.md
└── .github/
    └── workflows/
```

## Licencia

El repositorio aún no incluye una licencia de software. Su visibilidad pública por sí sola no concede permiso general para redistribuir el código. Se evalúan dos opciones.

- **AGPL-3.0** exige que quienes modifiquen el programa y permitan interactuar con él por red ofrezcan a esos usuarios el código fuente correspondiente de la versión modificada.
- **MIT** permite reutilizar, modificar y distribuir el software conservando los avisos de copyright y licencia.

La elección queda pendiente. La licencia del software es independiente de los derechos sobre los libros y de las condiciones de cada proveedor.
