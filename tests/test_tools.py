"""Testes das tools com a rede simulada (mock), sem chamar APIs reais."""
from unittest.mock import MagicMock, patch

import requests

from agent.tools import buscar_informacoes_local, consultar_clima, converter_moeda


def _resp(status=200, json_data=None):
    r = MagicMock()
    r.status_code = status
    r.json.return_value = json_data or {}
    return r


def test_converter_moeda_ok():
    dados = {"date": "2026-11-30", "rates": {"BRL": 2800.0}}
    with patch("agent.tools.requests.get", return_value=_resp(200, dados)):
        out = converter_moeda.invoke({"valor": 500, "moeda_origem": "eur", "moeda_destino": "brl"})
    assert "2800.00 BRL" in out


def test_converter_moeda_invalida():
    with patch("agent.tools.requests.get", return_value=_resp(404)):
        out = converter_moeda.invoke({"valor": 1, "moeda_origem": "XXX", "moeda_destino": "BRL"})
    assert "inválida" in out


def test_clima_cidade_inexistente():
    with patch("agent.tools.requests.get", return_value=_resp(200, {})):
        out = consultar_clima.invoke({"cidade": "Cidadeinexistente123"})
    assert "não encontrada" in out


def test_clima_erro_de_rede():
    with patch("agent.tools.requests.get", side_effect=requests.ConnectionError("sem rede")):
        out = consultar_clima.invoke({"cidade": "Roma"})
    assert out.startswith("Erro")


def test_wikipedia_nao_encontrado():
    with patch("agent.tools.requests.get", return_value=_resp(404)):
        out = buscar_informacoes_local.invoke({"local": "xyzabc"})
    assert "Não encontrei" in out
