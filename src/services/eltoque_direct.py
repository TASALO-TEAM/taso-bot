"""Consulta DIRECTA a la API de ElToque, sin pasar por taso-api (B1/B2).

Sirve para dos cosas:
  * /tdirect (solo admins): comprobar rapido si el fallo esta en taso-api o en ElToque.
  * Respaldo de /toque: si taso-api no responde, el dolar de ElToque sale igual.

Devuelve los datos en la forma que ya entiende `build_toque_new_message`
({"eltoque": {MONEDA: {"rate": float}}, "updated_at": iso}), con el mismo
mapeo de codigos que taso-api (ECU->EUR, USDT_TRC20->USDT).
"""

import time
from datetime import datetime, timezone
from typing import Any, Dict, Optional

import httpx

from src.config import settings

CURRENCY_MAP = {"USDT_TRC20": "USDT", "ECU": "EUR"}


class EltoqueDirectError(Exception):
    """Fallo al consultar ElToque, con motivo legible (sin datos sensibles)."""

    def __init__(self, reason: str, status: Optional[int] = None, latency_ms: int = 0):
        super().__init__(reason)
        self.reason = reason
        self.status = status
        self.latency_ms = latency_ms


async def fetch_eltoque_direct(
    timeout: float = 10.0,
    client: Optional[httpx.AsyncClient] = None,
) -> Dict[str, Any]:
    """Consulta ElToque directo. Devuelve {"data", "latency_ms", "status"}.

    Lanza EltoqueDirectError con el motivo si falla (nunca devuelve datos vacios).
    """
    key = settings.eltoque_api_key
    if not key:
        raise EltoqueDirectError("ELTOQUE API KEY sin configurar en el bot")

    headers = {"Authorization": f"Bearer {key}", "Accept": "application/json"}
    own = client is None
    http = client or httpx.AsyncClient()
    t0 = time.monotonic()

    def _ms() -> int:
        return int((time.monotonic() - t0) * 1000)

    try:
        try:
            resp = await http.get(settings.eltoque_api_url, headers=headers, timeout=timeout)
        except httpx.TimeoutException:
            raise EltoqueDirectError("timeout", latency_ms=_ms()) from None
        except httpx.RequestError as e:
            raise EltoqueDirectError(f"error de red ({type(e).__name__})", latency_ms=_ms()) from None
    finally:
        if own:
            await http.aclose()

    latency = _ms()
    status = resp.status_code
    if status in (401, 403):
        raise EltoqueDirectError(f"token invalido o vencido (HTTP {status})", status, latency)
    if status == 429:
        raise EltoqueDirectError("limite de peticiones (HTTP 429)", status, latency)
    if status >= 400:
        raise EltoqueDirectError(f"HTTP {status}", status, latency)

    try:
        payload = resp.json()
    except ValueError:
        raise EltoqueDirectError("la respuesta no es JSON", status, latency) from None

    tasas = payload.get("tasas") if isinstance(payload, dict) else None
    if not tasas:
        msg = payload.get("msg") if isinstance(payload, dict) else None
        raise EltoqueDirectError(f"respuesta sin tasas{': ' + str(msg)[:80] if msg else ''}", status, latency)

    rates: Dict[str, Dict[str, float]] = {}
    for code, value in tasas.items():
        try:
            rates[CURRENCY_MAP.get(code, code)] = {"rate": float(value)}
        except (TypeError, ValueError):
            continue
    if not rates:
        raise EltoqueDirectError("tasas con formato inesperado", status, latency)

    return {
        "data": {
            "eltoque": rates,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        },
        "latency_ms": latency,
        "status": status,
    }
