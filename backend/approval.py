import time
from urllib.parse import urlparse

APROVACAO_VALIDA_POR = 60 * 60       # 1 hora depois de aprovado
JANELA_PEDIDO_DUPLICADO = 5 * 60     # nao repete o pedido do mesmo dominio em 5 min

_pendentes = {}       # dominio -> {"pedido_em": timestamp}
_aprovados_ate = {}   # dominio -> timestamp de expiracao da aprovacao


def _dominio(url):
    return (urlparse(url).hostname or "").lower()


def pedir(url):
    """Registra um pedido de liberacao. Retorna (dominio, e_novo)."""
    d = _dominio(url)
    if not d:
        return None, False
    agora = time.time()
    pedido = _pendentes.get(d)
    e_novo = not (pedido and agora - pedido["pedido_em"] < JANELA_PEDIDO_DUPLICADO)
    if e_novo:
        _pendentes[d] = {"pedido_em": agora}
    return d, e_novo


def listar_pendentes():
    agora = time.time()
    return [
        {"dominio": d, "ha_segundos": int(agora - p["pedido_em"])}
        for d, p in sorted(_pendentes.items(), key=lambda kv: kv[1]["pedido_em"], reverse=True)
    ]


def aprovado(url):
    d = _dominio(url)
    return time.time() < _aprovados_ate.get(d, 0)


def aprovar(dominio):
    _aprovados_ate[dominio] = time.time() + APROVACAO_VALIDA_POR
    _pendentes.pop(dominio, None)


def negar(dominio):
    _pendentes.pop(dominio, None)
    _aprovados_ate.pop(dominio, None)