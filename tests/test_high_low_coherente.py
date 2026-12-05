"""High/Low 24h de /p: el rango debe contener al precio actual (bug 2026-12-04:
Binance daba 451 desde el VPS y se mostraba el low_24h atrasado de CoinGecko)."""
import pytest

from src.crypto_client import CryptoApiClient


def _cliente(binance=(0.0, 0.0), cc=(0.0, 0.0)):
    c = CryptoApiClient.__new__(CryptoApiClient)

    async def _b(_s):
        return binance

    async def _c(_s):
        return cc

    c._get_high_low_binance = _b
    c._get_high_low_cryptocompare = _c
    return c


def test_coherente_rango_valido():
    assert CryptoApiClient._hl_coherente(53000, 45000, 46000) == (53000, 45000)


def test_coherente_descarta_low_atrasado():
    # caso real: precio 45,969 y low 47,626 (>1% por encima del precio)
    assert CryptoApiClient._hl_coherente(53679, 47626, 45969) is None


def test_coherente_ensancha_si_queda_apenas_fuera():
    assert CryptoApiClient._hl_coherente(53000, 45500, 45400) == (53000, 45400)


def test_coherente_sin_precio_no_valida():
    assert CryptoApiClient._hl_coherente(53000, 47000, None) == (53000, 47000)
    assert CryptoApiClient._hl_coherente(0, 0, 100) is None


@pytest.mark.asyncio
async def test_binance_coherente_gana():
    c = _cliente(binance=(53826.0, 44800.0), cc=(1.0, 0.5))
    assert await c.get_high_low_24h("BTC", price=45757.0) == (53826.0, 44800.0)


@pytest.mark.asyncio
async def test_coingecko_atrasado_no_se_muestra():
    cg = {"high_24h": 53679, "low_24h": 47626}
    c = _cliente()
    assert await c.get_high_low_24h("BTC", coingecko_fallback=cg, price=45969.0) == (0.0, 0.0)


@pytest.mark.asyncio
async def test_coingecko_coherente_se_usa_como_ultimo_recurso():
    cg = {"high_24h": 53679, "low_24h": 44000}
    c = _cliente()
    assert await c.get_high_low_24h("HIVE", coingecko_fallback=cg, price=45969.0) == (53679, 44000)


@pytest.mark.asyncio
async def test_binance_incoherente_pasa_a_cryptocompare():
    c = _cliente(binance=(53000.0, 47000.0), cc=(53000.0, 44000.0))
    assert await c.get_high_low_24h("BTC", price=45969.0) == (53000.0, 44000.0)
