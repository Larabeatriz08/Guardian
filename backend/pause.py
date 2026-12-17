import os
import time

import bcrypt

DURACAO_PAUSA = 2 * 60 * 60   # 2 horas, em segundos
MAX_TENTATIVAS = 5
JANELA_TENTATIVAS = 15 * 60   # 15 minutos

_pausado_ate = 0.0
_tentativas = []  # lista de horarios (time.time()) das tentativas erradas recentes


def _hash():
    return os.getenv("GUARDIAN_PASSWORD_HASH", "")


def configurado():
    return bool(_hash())


def ativa():
    return time.time() < _pausado_ate


def segundos_restantes():
    return max(0, int(_pausado_ate - time.time()))


def _limpar_tentativas():
    agora = time.time()
    while _tentativas and agora - _tentativas[0] > JANELA_TENTATIVAS:
        _tentativas.pop(0)


def bloqueado_por_tentativas():
    _limpar_tentativas()
    return len(_tentativas) >= MAX_TENTATIVAS


def verificar_senha(senha):
    """Confere a senha sem ativar a pausa. Usado para aprovar/negar pedidos."""
    if not configurado():
        return False
    if bloqueado_por_tentativas():
        return False
    try:
        correta = bcrypt.checkpw(senha.encode("utf-8"), _hash().encode("utf-8"))
    except Exception:
        correta = False
    if correta:
        _tentativas.clear()
    else:
        _tentativas.append(time.time())
    return correta


def tentar_pausar(senha):
    """Retorna (sucesso: bool, motivo: str)."""
    global _pausado_ate
    if not configurado():
        return False, "sem_senha_configurada"
    if bloqueado_por_tentativas():
        return False, "muitas_tentativas"

    if not verificar_senha(senha):
        return False, "senha_incorreta"

    _pausado_ate = time.time() + DURACAO_PAUSA
    _tentativas.clear()
    return True, "ok"


def retomar_agora():
    """Cancela a pausa manualmente (sem senha; usado por um botao na mesma pagina)."""
    global _pausado_ate
    _pausado_ate = 0.0