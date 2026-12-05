"""Ruta central (taso-ai) de src/core/ai_logic.py, con un taso_ai falso y sin red."""
from types import SimpleNamespace
from unittest.mock import patch

import httpx
import pytest

from src.core import ai_logic


class _FakeAI:
    def __init__(self, aliases=("a", "b"), usable=True):
        self.aliases = list(aliases)
        self._usable = usable
        self.acquire_calls = []
        self.reports = []

    def usable(self, provider):
        return self._usable

    def acquire(self, provider, model, app, feature, priority, exclude):
        self.acquire_calls.append((app, feature, priority, list(exclude)))
        libres = [x for x in self.aliases if x not in exclude]
        return SimpleNamespace(key=f"k-{libres[0]}", alias=libres[0]) if libres else None

    def report(self, lease, status, retry=None):
        self.reports.append((lease.alias, status))

    def retry_after(self, headers):
        return None


def _resp(status, body=None):
    req = httpx.Request("POST", "https://x")
    return httpx.Response(status, request=req, json=body if body is not None else {})


class _Client:
    def __init__(self, respuestas):
        self._r = iter(respuestas)
        self.keys = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def post(self, url, headers=None, json=None):
        self.keys.append(headers["Authorization"].replace("Bearer ", ""))
        r = next(self._r)
        if isinstance(r, Exception):
            raise r
        return r


def _con(fake, client):
    return (patch.object(ai_logic, "_ai", fake),
            patch("src.core.ai_logic.httpx.AsyncClient", return_value=client))


@pytest.mark.asyncio
async def test_central_ok_reporta_200_y_etiqueta():
    fake, cli = _FakeAI(), _Client([_resp(200, {"choices": []})])
    p1, p2 = _con(fake, cli)
    with p1, p2:
        data = await ai_logic._call_groq_async({"model": "m"}, feature="spl", priority="background")
    assert data == {"choices": []}
    assert fake.reports == [("a", 200)]
    assert fake.acquire_calls[0][:3] == ("bot", "spl", "background")


@pytest.mark.asyncio
async def test_central_429_prueba_otra_key():
    fake, cli = _FakeAI(), _Client([_resp(429), _resp(200, {"ok": 1})])
    p1, p2 = _con(fake, cli)
    with p1, p2:
        data = await ai_logic._call_groq_async({"model": "m"})
    assert data == {"ok": 1}
    assert cli.keys == ["k-a", "k-b"]
    assert fake.reports == [("a", 429), ("b", 200)]


@pytest.mark.asyncio
async def test_central_400_se_relanza_sin_rotar():
    fake, cli = _FakeAI(), _Client([_resp(400)])
    p1, p2 = _con(fake, cli)
    with p1, p2, pytest.raises(httpx.HTTPStatusError):
        await ai_logic._call_groq_async({"model": "m"})
    assert len(fake.acquire_calls) == 1


@pytest.mark.asyncio
async def test_central_sin_cupo_lanza_runtimeerror():
    fake, cli = _FakeAI(aliases=()), _Client([])
    p1, p2 = _con(fake, cli)
    with p1, p2, pytest.raises(RuntimeError):
        await ai_logic._call_groq_async({"model": "m"})


@pytest.mark.asyncio
async def test_sin_cupo_groq_cae_a_nvidia_en_call_ai_async():
    fake = _FakeAI(aliases=())
    async def nv(payload):
        return {"choices": [{"message": {"content": "nv"}}]}
    with patch.object(ai_logic, "_ai", fake), patch.object(ai_logic, "_call_nvidia_async", nv), \
            patch.object(ai_logic, "_nvidia_key", lambda: "nvapi-x"), \
            patch.object(ai_logic.ai_config, "orden", lambda: ["groq", "nvidia"]):
        data = await ai_logic._call_ai_async({"model": "m"}, feature="ta")
    assert data["choices"][0]["message"]["content"] == "nv"


def test_ia_configurada_con_taso_ai_aunque_no_haya_keys_en_env():
    ajustes = SimpleNamespace(groq_api_key="", groq_api_keys=[], nvidia_api_key="")
    with patch("src.core.ai_logic.settings", ajustes):
        with patch.object(ai_logic, "_ai", _FakeAI(usable=True)):
            assert ai_logic._ia_configurada() is True
        with patch.object(ai_logic, "_ai", _FakeAI(usable=False)):
            assert ai_logic._ia_configurada() is False
        with patch.object(ai_logic, "_ai", None):
            assert ai_logic._ia_configurada() is False
