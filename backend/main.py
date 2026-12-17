from fastapi import BackgroundTasks, FastAPI
from pydantic import BaseModel

from backend import approval, classifier, db, lock, notify, pause, rules

app = FastAPI(title="Guardian")
db.init()


class TabEvent(BaseModel):
    url: str
    title: str = ""
    text: str = ""       # trecho do texto da pagina (vazio na 1a fase)
    active: bool = True  # False = aba em segundo plano


class PausaBody(BaseModel):
    senha: str


class DecisaoBody(BaseModel):
    dominio: str
    senha: str
    aprovar: bool


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/pause/status")
def pause_status():
    return {"ativa": pause.ativa(), "segundos_restantes": pause.segundos_restantes()}


@app.post("/pause")
def pause_post(body: PausaBody, background: BackgroundTasks):
    sucesso, motivo = pause.tentar_pausar(body.senha)
    if sucesso:
        background.add_task(notify.enviar, "sistema", "log", "guardian://pausado-por-2-horas")
    return {"sucesso": sucesso, "motivo": motivo}


@app.get("/approval/pending")
def approval_pending():
    return {"pendentes": approval.listar_pendentes()}


@app.post("/approval/decide")
def approval_decide(body: DecisaoBody):
    if not pause.verificar_senha(body.senha):
        return {"sucesso": False, "motivo": "senha_incorreta"}
    if body.aprovar:
        approval.aprovar(body.dominio)
    else:
        approval.negar(body.dominio)
    return {"sucesso": True}


@app.get("/lock/status")
def lock_status():
    return {"pendente": lock.pendente()}


@app.post("/lock/ack")
def lock_ack():
    lock.consumir()
    return {"ok": True}


@app.post("/event")
def event(e: TabEvent, background: BackgroundTasks):
    if pause.ativa():
        return {"action": "allow", "category": None}

    categoria, conf = rules.check(e.url, e.title)

    da_ia = False
    if categoria is None and e.text:
        categoria, conf = classifier.classify(e.url, e.title, e.text)
        da_ia = categoria is not None

    action = rules.decide(categoria)
    if da_ia and action == "block":
        if not classifier.PODE_BLOQUEAR or conf < classifier.MIN_CONF:
            action = "alert"

    # bloqueios graves (adulto/violencia) exigem sua aprovacao manual
    if action == "block":
        if approval.aprovado(e.url):
            action = "allow"
        else:
            dominio, e_novo = approval.pedir(e.url)
            if e_novo:
                lock.pedir_bloqueio()
                background.add_task(
                    notify.enviar, categoria, "block",
                    f"pedido-de-aprovacao://{dominio}",
                )

    if action == "allow" and not e.text:
        return {"action": action, "category": categoria}

    db.log(e.url, e.title, categoria or "none", action, conf)
    if action != "allow" and not (action == "block" and pause.ativa()):
        pass  # notificacao do bloqueio ja foi feita acima no caso de pedido novo
    if action == "alert" or action == "log":
        background.add_task(notify.enviar, categoria, action, e.url)
    return {"action": action, "category": categoria}