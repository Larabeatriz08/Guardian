import pytest

from backend import approval


@pytest.fixture(autouse=True)
def limpar():
    approval._pendentes.clear()
    approval._aprovados_ate.clear()


def test_pedir_cria_pendente_novo():
    d, novo = approval.pedir("https://site-ruim.com/pagina")
    assert d == "site-ruim.com"
    assert novo is True
    assert approval.listar_pendentes()[0]["dominio"] == "site-ruim.com"


def test_pedir_duas_vezes_rapido_nao_duplica():
    approval.pedir("https://site-ruim.com")
    d, novo = approval.pedir("https://site-ruim.com")
    assert novo is False


def test_aprovar_libera_o_dominio():
    approval.pedir("https://site-ruim.com")
    assert approval.aprovado("https://site-ruim.com") is False
    approval.aprovar("site-ruim.com")
    assert approval.aprovado("https://site-ruim.com") is True
    assert approval.listar_pendentes() == []


def test_negar_mantem_bloqueado():
    approval.pedir("https://site-ruim.com")
    approval.negar("site-ruim.com")
    assert approval.aprovado("https://site-ruim.com") is False
    assert approval.listar_pendentes() == []