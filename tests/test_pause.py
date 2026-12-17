import pytest

from backend import pause


@pytest.fixture(autouse=True)
def resetar(monkeypatch):
    import bcrypt
    hash_teste = bcrypt.hashpw(b"senha-correta-123", bcrypt.gensalt()).decode()
    monkeypatch.setenv("GUARDIAN_PASSWORD_HASH", hash_teste)
    pause._pausado_ate = 0.0
    pause._tentativas.clear()


def test_senha_certa_pausa():
    sucesso, motivo = pause.tentar_pausar("senha-correta-123")
    assert sucesso is True
    assert pause.ativa() is True


def test_senha_errada_nao_pausa():
    sucesso, motivo = pause.tentar_pausar("errada")
    assert sucesso is False
    assert motivo == "senha_incorreta"
    assert pause.ativa() is False


def test_sem_senha_configurada(monkeypatch):
    monkeypatch.delenv("GUARDIAN_PASSWORD_HASH", raising=False)
    sucesso, motivo = pause.tentar_pausar("qualquer")
    assert sucesso is False
    assert motivo == "sem_senha_configurada"


def test_bloqueia_apos_muitas_tentativas():
    for _ in range(5):
        pause.tentar_pausar("errada")
    sucesso, motivo = pause.tentar_pausar("senha-correta-123")
    assert sucesso is False
    assert motivo == "muitas_tentativas"


def test_retomar_agora_cancela_pausa():
    pause.tentar_pausar("senha-correta-123")
    assert pause.ativa() is True
    pause.retomar_agora()
    assert pause.ativa() is False


def test_verificar_senha_certa():
    assert pause.verificar_senha("senha-correta-123") is True


def test_verificar_senha_errada():
    assert pause.verificar_senha("errada") is False    