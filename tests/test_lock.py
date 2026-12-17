import pytest

from backend import lock


@pytest.fixture(autouse=True)
def limpar():
    lock.consumir()


def test_sem_pedido_nao_ha_pendencia():
    assert lock.pendente() is False


def test_pedido_fica_pendente():
    lock.pedir_bloqueio()
    assert lock.pendente() is True


def test_consumir_limpa_pendencia():
    lock.pedir_bloqueio()
    lock.consumir()
    assert lock.pendente() is False