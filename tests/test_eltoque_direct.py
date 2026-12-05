"""B1/B2: consulta directa a ElToque (/tdirect y respaldo de /toque)."""

from unittest.mock import AsyncMock, MagicMock, patch

import httpx
import pytest

from src.config import settings
from src.services import eltoque_direct as ed
from src.services.eltoque_direct import EltoqueDirectError, fetch_eltoque_direct


@pytest.fixture(autouse=True)
def _key(monkeypatch):
    monkeypatch.setattr(settings, "eltoque_api_key", "k-test")


def _cliente(handler):
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


@pytest.mark.asyncio
async def test_ok_mapea_codigos_y_formato():
    def h(req):
        assert req.headers["authorization"] == "Bearer k-test"
        return httpx.Response(200, json={"tasas": {"USD": 515, "ECU": 580.5, "USDT_TRC20": 560}})

    async with _cliente(h) as c:
        r = await fetch_eltoque_direct(client=c)
    rates = r["data"]["eltoque"]
    assert rates == {"USD": {"rate": 515.0}, "EUR": {"rate": 580.5}, "USDT": {"rate": 560.0}}
    assert r["data"]["updated_at"] and r["status"] == 200


@pytest.mark.asyncio
async def test_sin_key_no_sale_a_red():
    settings.eltoque_api_key = ""
    with pytest.raises(EltoqueDirectError, match="sin configurar"):
        await fetch_eltoque_direct()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "resp,texto",
    [
        (httpx.Response(401, json={}), "token invalido"),
        (httpx.Response(429, json={}), "429"),
        (httpx.Response(500, json={}), "HTTP 500"),
        (httpx.Response(200, text="<html>"), "no es JSON"),
        (httpx.Response(200, json={"msg": "x"}), "sin tasas"),
        (httpx.Response(200, json={"tasas": {"USD": "abc"}}), "formato inesperado"),
    ],
)
async def test_errores_con_motivo(resp, texto):
    async with _cliente(lambda req: resp) as c:
        with pytest.raises(EltoqueDirectError) as e:
            await fetch_eltoque_direct(client=c)
    assert texto in e.value.reason
    assert "k-test" not in e.value.reason  # nunca filtrar la clave


@pytest.mark.asyncio
async def test_timeout_y_red():
    def lento(req):
        raise httpx.ReadTimeout("t")

    def caido(req):
        raise httpx.ConnectError("c")

    async with _cliente(lento) as c:
        with pytest.raises(EltoqueDirectError, match="timeout"):
            await fetch_eltoque_direct(client=c)
    async with _cliente(caido) as c:
        with pytest.raises(EltoqueDirectError, match="error de red"):
            await fetch_eltoque_direct(client=c)


@pytest.mark.asyncio
async def test_respaldo_devuelve_none_si_directo_falla():
    from src.handlers import tasalo

    with patch.object(ed, "fetch_eltoque_direct", AsyncMock(side_effect=EltoqueDirectError("x"))):
        assert await tasalo._toque_directo_respaldo() is None
    datos = {"data": {"eltoque": {"USD": {"rate": 1.0}}}}
    with patch.object(ed, "fetch_eltoque_direct", AsyncMock(return_value=datos)):
        assert await tasalo._toque_directo_respaldo() == datos["data"]


@pytest.mark.asyncio
async def test_tdirect_solo_admin():
    from src.handlers import tdirect

    upd = MagicMock()
    upd.effective_user.id = 1
    upd.message.reply_text = AsyncMock()
    with patch.object(tdirect, "is_admin", return_value=False):
        await tdirect.tdirect_command(upd, MagicMock())
    upd.message.reply_text.assert_awaited_once()
    assert "administradores" in upd.message.reply_text.await_args.args[0]


@pytest.mark.asyncio
async def test_tdirect_diagnostico_usd_coincide():
    from src.handlers import tdirect

    loading = MagicMock()
    loading.edit_text = AsyncMock()
    upd = MagicMock()
    upd.effective_user.id = 1
    upd.message.reply_text = AsyncMock(return_value=loading)
    api = MagicMock()
    api.get_eltoque = AsyncMock(return_value={"ok": True, "rates": {"USD": {"rate": 515.0}}})
    ctx = MagicMock()
    ctx.bot_data = {"api_client": api}
    directo = {"data": {"eltoque": {"USD": {"rate": 515.0}}, "updated_at": "2026-12-04T00:00:00+00:00"},
               "latency_ms": 120, "status": 200}
    with patch.object(tdirect, "is_admin", return_value=True), \
         patch.object(tdirect, "fetch_eltoque_direct", AsyncMock(return_value=directo)):
        await tdirect.tdirect_command(upd, ctx)
    texto = loading.edit_text.await_args.args[0]
    assert "Diagnostico" in texto and "coincide" in texto and "120 ms" in texto


@pytest.mark.asyncio
async def test_tdirect_directo_falla_api_ok_no_revienta():
    from src.handlers import tdirect

    loading = MagicMock()
    loading.edit_text = AsyncMock()
    upd = MagicMock()
    upd.effective_user.id = 1
    upd.message.reply_text = AsyncMock(return_value=loading)
    ctx = MagicMock()
    ctx.bot_data = {}  # sin cliente de la API
    with patch.object(tdirect, "is_admin", return_value=True), \
         patch.object(tdirect, "fetch_eltoque_direct", AsyncMock(side_effect=EltoqueDirectError("timeout", latency_ms=10000))):
        await tdirect.tdirect_command(upd, ctx)
    texto = loading.edit_text.await_args.args[0]
    assert "timeout" in texto and "cliente no disponible" in texto
