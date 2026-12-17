import time

_pedido_em = 0.0
JANELA = 30  # segundos: tempo em que o pedido de trava fica "valendo" para o watcher pegar


def pedir_bloqueio():
    global _pedido_em
    _pedido_em = time.time()


def pendente():
    return time.time() - _pedido_em < JANELA


def consumir():
    global _pedido_em
    _pedido_em = 0.0