"""
Integração com a API externa ViaCEP (https://viacep.com.br).

Dado um CEP, busca o endereço completo. É a integração externa obrigatória
do trabalho: ao cadastrar um cliente com CEP, preenchemos o endereço sozinho.
"""
import re
import httpx


class ViaCEPError(Exception):
    """Erro ao consultar o ViaCEP (CEP inválido ou não encontrado)."""


def buscar_endereco_por_cep(cep: str) -> dict:
    """
    Consulta o ViaCEP e devolve um dicionário com os campos de endereço.
    Lança ViaCEPError se o CEP for inválido ou não existir.
    """
    cep_limpo = re.sub(r"\D", "", cep or "")
    if len(cep_limpo) != 8:
        raise ViaCEPError("CEP deve conter 8 dígitos")

    url = f"https://viacep.com.br/ws/{cep_limpo}/json/"
    try:
        resposta = httpx.get(url, timeout=5.0)
        resposta.raise_for_status()
    except httpx.HTTPError as e:
        raise ViaCEPError(f"Falha ao consultar o ViaCEP: {e}") from e

    dados = resposta.json()
    # O ViaCEP retorna {"erro": true} quando o CEP não existe.
    if dados.get("erro"):
        raise ViaCEPError("CEP não encontrado")

    return {
        "cep": cep_limpo,
        "logradouro": dados.get("logradouro"),
        "bairro": dados.get("bairro"),
        "cidade": dados.get("localidade"),
        "estado": dados.get("uf"),
    }
