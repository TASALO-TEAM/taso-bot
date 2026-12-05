# TASALO-Bot

Bot de Telegram para consultar tasas de cambio de Cuba, precios y análisis cripto, y noticias del mercado — con alertas, panel admin y sistema de tickets.

![Estado](https://img.shields.io/badge/estado-activo-success)
![Versión](https://img.shields.io/badge/versión-0.41-blue)
![Python](https://img.shields.io/badge/python-3.14-blue)
![Tests](https://img.shields.io/badge/tests-1190%2B%20passing-success)

## Features

### 💱 Tasas de cambio
- ✅ `/tasalo` — El Toque y BCC juntas, con botones de actualizar/provincias/históricos
- ✅ `/toque`, `/bcc` — tasas individuales con flecha de tendencia
- ✅ `/toqueimg` — imagen diaria de El Toque, con alertas configurables (hora personalizada, foto/documento)
- ✅ `/qp` — tasas P2P de QvaPay

### 🪙 Cripto y trading
- ✅ `/p` — precio detallado (CoinGecko + CoinMarketCap con rotación de fuentes), ATH/ATL, supply
- ✅ `/ta` y `/graf` — análisis técnico y gráficos de velas con indicadores, por temporalidad
- ✅ `/mk` — resumen rápido del mercado
- ✅ `/spl` — spotlight del mercado (Fear & Greed, Altcoin Season, dominancia, top gainers/losers, narrativa IA vía Groq), cacheado 15 min para todos los usuarios
- ✅ `/tspl` — spotlight completo estilo newsletter (lede + noticias curadas por IA + resumen de mercado + radar), digest diario vía scheduler
- ✅ `/news` — noticias cripto directas (por moneda, tópico o texto libre) vía NewsData.io, sin curación de IA
- ✅ `/alert` — alertas de precio, creables también desde botones de `/p`, `/ta` y `/graf`
- ✅ `/mapa` — mapa de calor (treemap) de cripto 24 h / 7 d, forex, acciones del S&P 500 e índices (Nasdaq, Dow, Europa, Nikkei, Hang Seng, Asia, índices mundiales), con resumen y análisis breve de TASALO IA
- ✅ `/explorar` — pega una dirección Bitcoin o EVM (0x...), una factura Lightning, un usuario de Hive o un hash de transacción y el bot lo identifica y consulta (solo lectura)

### 🔑 Administración
- ✅ `/refresh`, `/status` (panel con botones + métricas + jobs del scheduler), `/health`
- ✅ `/log` — logs de bot/api/web/gcg sin necesitar SSH, con rotación y entrega por Telegram
- ✅ `/tdirect` - ElToque consultado directo (sin taso-api) + diagnostico de latencia y coincidencia del USD; solo admins. Si taso-api cae, `/toque` usa esta via como respaldo (requiere `ELTOQUE_API_KEY` en el .env del bot)
- ✅ `/ads` — gestión de anuncios inyectados (crear/activar/desactivar/patrocinar/peso)
- ✅ `/ms` — difusión de mensajes o fotos a todos los usuarios, con vista previa y confirmación
- ✅ `/msapp` — publicar mensajes en la app Android
- ✅ `/db` — backups y mantenimiento de la base de datos
- ✅ `/ia` — elegir proveedor principal y de respaldo (Groq / NVIDIA) y el modelo de TASALO IA
- ✅ `/tkt list` / `/tkt active` / `/tkt show <id>` — gestión de tickets de usuarios

### ℹ️ Utilidades
- ✅ `/start` — menú principal con accesos directos
- ✅ Todo el bot se puede usar solo con botones: `/start` abre un menú con Inicio y Atrás en cada pantalla, y los comandos con argumentos tienen selectores (moneda, temporalidad, otra moneda por texto)
- ✅ `/help` / `/ayuda` — ayuda en dos niveles (resumen + ficha por comando), con alias en lenguaje natural
- ✅ `/tkt` — reportar bugs o pedir promoción/anuncio, con notificaciones de estado
- ✅ `/y` — progreso del año y frase del día
- ✅ Fallback automático a texto si falla la generación de imagen; timeouts configurables; error handling global; logging estructurado

## Requisitos del Sistema

### Mínimos
- Python 3.14 (el usado en producción y en las pruebas; no se verificó un mínimo menor)
- 256 MB RAM (medido en producción: ~70 MB en reposo, ~150 MB tras horas de uso)
- 50 MB almacenamiento
- Conexión a Internet

### Recomendados
- Python 3.14 (el usado en producción y en las pruebas; no se verificó un mínimo menor)
- 512 MB RAM
- 100 MB almacenamiento
- Conexión estable a taso-api

## Instalación

### 1. Clonar el repositorio

```bash
cd /home/ersus/tasalo/taso-bot
```

### 2. Instalar uv (package manager)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 3. Crear entorno virtual e instalar dependencias

```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
```

### 4. Descargar fuentes tipográficas

El bot usa JetBrains Mono y Space Grotesk para generar las imágenes.

```bash
python src/image_generator.py
```

### 5. Configurar variables de entorno

```bash
cp .env.example .env
```

Editar `.env` con tus valores:

```bash
# Token del bot (obtenido de @BotFather)
TELEGRAM_BOT_TOKEN=1234567890:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsaw

# Tus IDs de administrador (obtener con @userinfobot)
ADMIN_CHAT_IDS=123456789

# URL de taso-api
TASALO_API_URL=http://localhost:8000

# API key admin (mismo valor que ADMIN_API_KEY en taso-api)
TASALO_ADMIN_KEY=your_secret_admin_key_here

# Timeouts y logging
API_TIMEOUT_SECONDS=15
LOG_LEVEL=INFO
```

### 6. Iniciar taso-api (requisito previo)

El bot requiere que `taso-api` esté corriendo:

```bash
# En otra terminal
cd /home/ersus/tasalo/taso-api
source .venv/bin/activate
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### 7. Correr el bot

```bash
python src/main.py
```

## Comandos Disponibles

**Tasas de cambio**

| Comando | Descripción | Disponibilidad |
|---------|-------------|----------------|
| `/tasalo` | Todas las tasas juntas (El Toque, BCC) | Todos los usuarios |
| `/toque` | Tasa de El Toque | Todos los usuarios |
| `/bcc` | Tasa oficial del Banco Central de Cuba | Todos los usuarios |
| `/toqueimg` | Imagen diaria de El Toque, con alertas configurables | Todos los usuarios |
| `/qp` | Tasas P2P de QvaPay | Todos los usuarios |

**Criptomonedas y trading**

| Comando | Descripción | Disponibilidad |
|---------|-------------|----------------|
| `/p` | Precio detallado, ej. /p btc | Todos los usuarios |
| `/ta` | Análisis técnico, ej. /ta btcusdt | Todos los usuarios |
| `/graf` | Gráfico de velas con indicadores | Todos los usuarios |
| `/mk` | Resumen rápido del mercado | Todos los usuarios |
| `/spl` | Spotlight del mercado, datos y narrativa IA | Todos los usuarios |
| `/tspl` | Spotlight completo tipo newsletter | Todos los usuarios |
| `/news` | Noticias cripto directas, por moneda, tema o texto libre | Todos los usuarios |
| `/alert` | Ver o crear alertas de precio | Todos los usuarios |
| `/mapa` | Mapa de calor cripto, forex y acciones, con análisis de TASALO IA | Todos los usuarios |
| `/explorar` | Explorador de direcciones BTC, facturas Lightning, usuarios de Hive y hashes | Todos los usuarios |

**Año y utilidades**

| Comando | Descripción | Disponibilidad |
|---------|-------------|----------------|
| `/y` | Progreso del año y frase del día | Todos los usuarios |
| `/start` | Menú principal | Todos los usuarios |
| `/help` | Ayuda por categorías o detalle de un comando | Todos los usuarios |
| `/tkt` | Reportar un bug o pedir una promoción o anuncio | Todos los usuarios |

**Administración**

| Comando | Descripción | Disponibilidad |
|---------|-------------|----------------|
| `/health` | Verificar conexión con el backend | Solo administradores |
| `/refresh` | Forzar refresco inmediato en backend | Solo administradores |
| `/status` | Panel de estado del scheduler y métricas | Solo administradores |
| `/log` | Logs de bot, api, web y gcg sin SSH | Solo administradores |
| `/ads` | Gestión de anuncios inyectados | Solo administradores |
| `/ms` | Difundir mensaje o foto a todos los usuarios | Solo administradores |
| `/msapp` | Publicar mensaje en la app Android | Solo administradores |
| `/db` | Backups y mantenimiento de la BD | Solo administradores |
| `/ia` | Proveedor, respaldo y modelo de TASALO IA | Solo administradores |
| `/tkt list` `/tkt active` `/tkt show` | Gestión de tickets de usuarios | Solo administradores |

## Botones Inline

Cuando usas `/tasalo`, el bot envía una imagen con botones:

| Botón | Acción | Callback |
|-------|--------|----------|
| 🔄 Actualizar | Refresca datos y actualiza mensaje | `tasalo_refresh` |
| 🗺 Ver provincias | Muestra tasas por provincia | `tasalo_provincias` |
| 🔙 Volver | Vuelve a la vista principal | `tasalo_back` |

## Comando /toqueimg 📸

El comando `/toqueimg` muestra la imagen de la tasa diaria de ElToque con opciones para configurar alertas:

### Flujo de Uso

1. **Usuario envía `/toqueimg`**
   - Bot captura imagen desde taso-api
   - Muestra imagen con caption y botones

2. **Botones disponibles (sin alerta):**
   - 🔔 **Activar alerta (7:15 AM)** - Configura alerta default
   - ⏰ **Elegir hora personalizada** - Usuario elige hora (HH:MM)
   - 🔄 **Actualizar imagen** - Refresca imagen

3. **Botones disponibles (con alerta activa):**
   - ✅ **Alerta activa** - Muestra estado actual
   - ⏰ **Cambiar hora** - Modifica hora de alerta
   - 📄 **Cambiar formato** - Foto o Documento
   - ❌ **Desactivar alerta** - Elimina alerta
   - 🔄 **Actualizar imagen** - Refresca imagen

### Alertas Diarias

- **Hora default:** 7:15 AM (hora Cuba / UTC-4)
- **Hora personalizada:** Usuario elige formato HH:MM
- **Formato:** Foto (default) o Documento
- **Envío automático:** Bot envía imagen a la hora configurada
- **Gestión:** Activar/desactivar/modificar desde `/toqueimg`

### Ejemplo de Configuración

```
Usuario: /toqueimg
Bot: 📸 Capturando imagen...
Bot: [Imagen con caption y botones]

Usuario: [toca ⏰ Elegir hora personalizada]
Bot: ⏰ Elegir Hora Personalizada
     Envíame la hora en formato HH:MM (ej: 08:30, 22:00)
     La hora es de Cuba (UTC-4).

Usuario: 08:30
Bot: ✅ Alerta configurada!
     Recibirás la imagen diaria a las 08:30 (hora Cuba).
```

## Testing

```bash
# Todos los tests
pytest

# Tests con output detallado
pytest -v

# Tests específicos
pytest tests/test_config.py -v
pytest tests/test_api_client.py -v
pytest tests/test_formatters.py -v
pytest tests/test_image_generator.py -v
pytest tests/test_handlers.py -v
pytest tests/test_admin_handlers.py -v
pytest tests/test_news.py -v
pytest tests/test_help_handler.py -v
pytest tests/test_log_handler.py -v

# Con coverage
pytest --cov=src --cov-report=term-missing
```

## Estructura del Proyecto

```
taso-bot/
├── .env.example          # Template de variables de entorno
├── .gitignore
├── README.md
├── requirements.txt
├── fonts/                # Fuentes descargadas
│   ├── JetBrainsMono-Regular.ttf
│   └── SpaceGrotesk-Regular.ttf
├── docs/plans/           # Documentos de diseño y planes
└── src/
    ├── __init__.py
    ├── main.py             # Entry point, registro de handlers, error handler global
    ├── config.py           # Configuración con pydantic-settings
    ├── build_info.py       # Versión del bot + info de build (commit/fecha)
    ├── api_client.py       # Cliente HTTP para taso-api
    ├── crypto_client.py    # Cliente de precios cripto (CoinMarketCap/CryptoCompare/CoinGecko)
    ├── coingecko_client.py # Cliente específico de CoinGecko
    ├── newsdata_client.py  # Cliente de NewsData.io para /news y /tspl
    ├── formatters.py       # Formateo de texto Markdown
    ├── image_generator.py  # Generación de imágenes Pillow
    ├── cache.py            # Cache compartido (ej. /spl, /tspl)
    ├── logger.py           # Logging estructurado por archivo
    ├── core/               # i18n, config compartida, análisis avanzado de BTC
    ├── services/           # Schedulers y jobs de fondo (alertas, digest diario, logs)
    ├── utils/               # Permisos, manejo de archivos, suscripciones
    ├── menu.py             # Menú por botones (Inicio / Atrás)
    ├── pick.py             # Selectores de moneda y temporalidad
    ├── callback_data.py    # Formato v2 de callback_data (un separador, tope de 64 bytes)
    ├── ia_admin.py         # /ia (proveedor y modelo de TASALO IA)
    ├── heatmap/            # /mapa: datos, treemap y render con Pillow
    ├── explorer/           # /explorar: clasificador, fuentes, presentación, límite por usuario
    └── handlers/
        ├── start.py        # /start
        ├── help.py         # /help, /ayuda
        ├── tasalo.py       # /tasalo, /toque, /bcc + callbacks
        ├── toqueimg.py      # /toqueimg + alertas de imagen diaria
        ├── admin.py         # /refresh, /status
        ├── logs.py          # /log
        ├── p.py             # /p
        ├── ta.py            # /ta
        ├── trading.py       # /graf, /mk
        ├── alert.py         # /alert
        ├── spl.py           # /spl
        ├── tspl.py          # /tspl
        ├── news.py          # /news
        ├── ads.py           # /ads
        ├── ms.py            # /ms
        ├── tkt.py           # /tkt
        ├── y.py             # /y
        ├── mapa.py          # /mapa
        ├── qp.py            # /qp
        ├── db.py            # /db
        ├── msapp.py         # /msapp
        └── callback_router.py # Router consolidado de callbacks inline
```

## Guía de Producción

### Opción 1: systemd (VPS/Linux)

1. **Crear servicio systemd:**

```bash
sudo nano /etc/systemd/system/tasalo-bot.service
```

```ini
[Unit]
Description=TASALO Telegram Bot
After=network.target taso-api.service

[Service]
Type=simple
User=tasalo
Group=tasalo
WorkingDirectory=/home/tasalo/taso-bot
Environment="PATH=/home/tasalo/taso-bot/.venv/bin"
ExecStart=/home/tasalo/taso-bot/.venv/bin/python src/main.py
Restart=always
RestartSec=10

# Logging
StandardOutput=journal
StandardError=journal
SyslogIdentifier=tasalo-bot

# Security
NoNewPrivileges=true
PrivateTmp=true

[Install]
WantedBy=multi-user.target
```

2. **Habilitar y iniciar:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable tasalo-bot
sudo systemctl start tasalo-bot
sudo systemctl status tasalo-bot
```

3. **Ver logs:**

```bash
sudo journalctl -u tasalo-bot -f
```

### Opción 2: Docker

```dockerfile
FROM python:3.12-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Instalar uv
RUN curl -LsSf https://astral.sh/uv/install.sh | sh

# Copiar archivos
COPY requirements.txt .
COPY src/ src/
COPY fonts/ fonts/

# Instalar dependencias Python
RUN uv pip install -r requirements.txt

# Variables de entorno
ENV PYTHONUNBUFFERED=1
ENV LOG_LEVEL=INFO

CMD ["python", "src/main.py"]
```

```bash
docker build -t tasalo-bot .
docker run -d \
  --name tasalo-bot \
  --env-file .env \
  --network tasalo-network \
  tasalo-bot
```

### Opción 3: tmux/screen (Desarrollo)

```bash
# Con tmux
tmux new -s tasalo-bot
source .venv/bin/activate
python src/main.py
# Ctrl+B, D para detach

# Reattach
tmux attach -t tasalo-bot
```

## Solución de Problemas

### El bot no responde

1. Verifica que el token es correcto en `.env`
2. Revisa los logs en busca de errores
3. Verifica que el bot esté online con @BotFather

### Error de conexión con taso-api

```bash
# Verificar que taso-api está corriendo
curl http://localhost:8000/api/v1/health

# Debe responder: {"ok": true, "db": "connected"}
```

### Los comandos admin no funcionan

1. Verifica que tu `user_id` está en `ADMIN_CHAT_IDS`
2. Verifica que `TASALO_ADMIN_KEY` coincide con `ADMIN_API_KEY` en taso-api
3. Testea los endpoints admin directamente:

```bash
curl -H "X-API-Key: tu_clave" http://localhost:8000/api/v1/admin/status
```

### Las imágenes no se generan

1. Verifica que las fuentes existen en `fonts/`
2. Ejecuta `python src/image_generator.py` para descargar fuentes
3. Revisa permisos de escritura en el directorio

### Logs muy verbosos

Cambia `LOG_LEVEL` en `.env`:

```bash
LOG_LEVEL=WARNING  # Solo warnings y errores
```

## Enlaces

- **Diseño:** `/home/ersus/tasalo/plans/2026-03-22-tasalo-bot-design.md`
- **Progreso:** `/home/ersus/tasalo/plans/PROGRESS.md`
- **Continuidad:** `/home/ersus/tasalo/plans/CONTINUITY.md`
- **taso-api:** `/home/ersus/tasalo/taso-api/README.md`
- **taso-gcg** (moderación de grupos/canales + RSS): `/home/ersus/tasalo/taso-gcg/README.md`

## Licencia

MIT © 2026 TASALO
