"""/tdirect (solo admins): ElToque consultado DIRECTO, sin taso-api.

Muestra el mismo mensaje que /toque, pero con los datos de la consulta directa,
y un bloque de diagnostico: latencia y estado de la consulta directa frente a la
que hace taso-api. Sirve para saber en segundos si un fallo esta en ElToque o en
la API (incidente 2026-12-04).
"""

import asyncio
import logging
import time
from typing import Any, Dict, Optional

from telegram import Update
from telegram.ext import ContextTypes

from src.formatters import build_toque_new_message
from src.services.eltoque_direct import EltoqueDirectError, fetch_eltoque_direct
from src.utils.permissions import is_admin

logger = logging.getLogger(__name__)


def _limpio(texto: str) -> str:
    """Quita caracteres que rompen el Markdown de Telegram."""
    return str(texto).replace("_", " ").replace("*", "").replace("`", "").replace("[", "(")[:90]


async def _directo() -> tuple[Optional[Dict[str, Any]], str]:
    try:
        r = await fetch_eltoque_direct()
        n = len(r["data"]["eltoque"])
        return r["data"], f"✅ Directo a ElToque: {r['latency_ms']} ms, {n} monedas"
    except EltoqueDirectError as e:
        return None, f"❌ Directo a ElToque: {_limpio(e.reason)} ({e.latency_ms} ms)"
    except Exception as e:  # nunca romper el comando de diagnostico
        return None, f"❌ Directo a ElToque: error inesperado ({type(e).__name__})"


async def _via_api(api_client) -> tuple[Optional[Dict[str, Any]], str]:
    t0 = time.monotonic()
    try:
        resp = await asyncio.wait_for(api_client.get_eltoque(), timeout=15)
    except Exception as e:
        return None, f"❌ taso-api: {type(e).__name__} ({int((time.monotonic() - t0) * 1000)} ms)"
    ms = int((time.monotonic() - t0) * 1000)
    if not resp:
        return None, f"❌ taso-api: sin respuesta valida ({ms} ms)"
    extra = " (dato viejo/stale)" if resp.get("stale") else ""
    return resp, f"✅ taso-api: {ms} ms{extra}"


def _usd(rates: Any) -> Optional[float]:
    try:
        v = rates["USD"]
        return float(v["rate"] if isinstance(v, dict) else v)
    except Exception:
        return None


async def tdirect_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    user_id = update.effective_user.id if update.effective_user else 0
    if not is_admin(user_id):
        await update.message.reply_text("⛔ Comando solo para administradores.")
        return

    loading = await update.message.reply_text("⏳ Consultando ElToque directo y via taso-api...")
    api_client = context.bot_data.get("api_client")

    (directo, linea_directo), (api, linea_api) = await asyncio.gather(
        _directo(),
        _via_api(api_client) if api_client else _sin_api(),
    )

    diag = ["", "🔧 Diagnostico", linea_directo, linea_api]
    d_usd = _usd(directo["eltoque"]) if directo else None
    a_usd = _usd(api.get("rates")) if api else None
    if d_usd is not None and a_usd is not None:
        diag.append("🟰 USD coincide" if abs(d_usd - a_usd) < 0.01 else f"⚠️ USD difiere: directo {d_usd:g} vs API {a_usd:g}")

    if directo:
        texto = build_toque_new_message(directo)
    else:
        texto = "❌ No se pudo consultar ElToque directo."
    texto = texto + "\n" + "\n".join(diag)

    try:
        await loading.edit_text(texto, parse_mode="Markdown")
    except Exception:
        await loading.edit_text(texto)  # sin formato si el Markdown falla


async def _sin_api() -> tuple[None, str]:
    return None, "❌ taso-api: cliente no disponible en el bot"
