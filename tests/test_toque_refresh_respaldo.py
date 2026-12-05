"""Respaldo directo (B2) tambien en el boton Actualizar de /toque."""
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.handlers import tasalo

DATOS = {"eltoque": {"USD": {"rate": 515.0}}, "updated_at": "2026-12-04T12:00:00Z"}


def _update(source="toque"):
    q = MagicMock()
    q.data = f"{source}_refresh"
    q.answer = AsyncMock()
    q.edit_message_text = AsyncMock()
    u = MagicMock()
    u.callback_query = q
    return u, q


def _ctx(latest):
    api = MagicMock()
    api.get_latest = AsyncMock(return_value=latest)
    c = MagicMock()
    c.bot_data = {"api_client": api}
    return c


async def _correr(latest, directo, source="toque"):
    u, q = _update(source)
    with patch.object(tasalo, "_toque_directo_respaldo", AsyncMock(return_value=directo)) as resp, \
         patch.object(tasalo, "get_ad_block", AsyncMock(return_value="")), \
         patch.object(tasalo, "build_toque_new_message", lambda d: "TOQUE"), \
         patch.object(tasalo, "build_bcc_only_message", lambda d: "BCC"):
        await tasalo.source_refresh_callback(u, _ctx(latest))
    return q, resp


@pytest.mark.asyncio
async def test_refresh_toque_api_caida_usa_directo():
    q, resp = await _correr(None, DATOS)
    resp.assert_awaited_once()
    texto = q.edit_message_text.await_args.kwargs["text"]
    assert texto.startswith("TOQUE") and tasalo._AVISO_DIRECTO in texto


@pytest.mark.asyncio
async def test_refresh_toque_api_ok_no_toca_directo():
    q, resp = await _correr({"ok": True, "data": DATOS}, DATOS)
    resp.assert_not_awaited()
    assert tasalo._AVISO_DIRECTO not in q.edit_message_text.await_args.kwargs["text"]


@pytest.mark.asyncio
async def test_refresh_toque_api_y_directo_caidos_avisa():
    q, resp = await _correr(None, None)
    q.edit_message_text.assert_not_awaited()
    assert q.answer.await_args.kwargs.get("show_alert") is True


@pytest.mark.asyncio
async def test_refresh_bcc_no_usa_directo():
    q, resp = await _correr(None, DATOS, source="bcc")
    resp.assert_not_awaited()
    q.edit_message_text.assert_not_awaited()
