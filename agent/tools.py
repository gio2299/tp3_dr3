"""Ferramentas externas (tools) usadas pelo agente de viagens.

Todas usam APIs públicas e gratuitas, sem necessidade de chave.
A docstring de cada tool é lida pelo LLM para decidir QUANDO usá-la.
"""
import requests
from langchain_core.tools import tool

TIMEOUT = 10  # segundos


@tool
def consultar_clima(cidade: str) -> str:
    """Consulta o clima atual de uma cidade (temperatura, vento e precipitação).
    Use quando o usuário perguntar sobre tempo, clima ou temperatura.
    Entrada: nome da cidade, ex: 'Lisboa'."""
    try:
        # 1) Converte o nome da cidade em coordenadas
        geo = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": cidade, "count": 1, "language": "pt"},
            timeout=TIMEOUT,
        ).json()
        if not geo.get("results"):
            return f"Cidade '{cidade}' não encontrada."
        local = geo["results"][0]

        # 2) Busca o clima atual nas coordenadas
        clima = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": local["latitude"],
                "longitude": local["longitude"],
                "current": "temperature_2m,wind_speed_10m,precipitation",
            },
            timeout=TIMEOUT,
        ).json()["current"]

        return (
            f"{local['name']} ({local.get('country', '')}): "
            f"{clima['temperature_2m']}°C, vento {clima['wind_speed_10m']} km/h, "
            f"precipitação {clima['precipitation']} mm."
        )
    except (requests.RequestException, KeyError, ValueError) as e:
        return f"Erro ao consultar o clima: {e}"


@tool
def converter_moeda(valor: float, moeda_origem: str, moeda_destino: str) -> str:
    """Converte um valor entre moedas usando a cotação atual.
    Use quando o usuário falar de dinheiro, câmbio ou orçamento.
    Entrada: valor numérico e códigos de 3 letras, ex: 500, 'EUR', 'BRL'."""
    origem, destino = moeda_origem.upper(), moeda_destino.upper()
    try:
        resp = requests.get(
            "https://api.frankfurter.dev/v1/latest",
            params={"amount": valor, "from": origem, "to": destino},
            timeout=TIMEOUT,
        )
        if resp.status_code != 200:
            return f"Moeda inválida ou não suportada ({origem}->{destino})."
        dados = resp.json()
        convertido = dados["rates"][destino]
        return f"{valor} {origem} = {convertido:.2f} {destino} (cotação de {dados['date']})."
    except (requests.RequestException, KeyError, ValueError) as e:
        return f"Erro ao converter moeda: {e}"


@tool
def buscar_informacoes_local(local: str) -> str:
    """Busca um resumo da Wikipédia sobre um destino ou ponto turístico.
    Use quando o usuário quiser saber sobre um lugar, monumento ou cidade.
    Entrada: nome do local, ex: 'Coliseu'."""
    try:
        resp = requests.get(
            f"https://pt.wikipedia.org/api/rest_v1/page/summary/{local.replace(' ', '_')}",
            headers={"User-Agent": "agente-viagem-tp3/1.0"},
            timeout=TIMEOUT,
        )
        if resp.status_code != 200:
            return f"Não encontrei informações sobre '{local}'."
        return resp.json().get("extract", "Sem resumo disponível.")
    except (requests.RequestException, ValueError) as e:
        return f"Erro ao buscar informações: {e}"


TOOLS = [consultar_clima, converter_moeda, buscar_informacoes_local]
