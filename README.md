# 🛡️ Guardian

![CI](https://github.com/Larabeatriz08/guardian/actions/workflows/ci.yml/badge.svg)

Controle parental transparente, local e com IA: identifica e bloqueia conteúdo
impróprio (pornografia, violência, drogas, linguagem ofensiva) em qualquer site,
incluindo "guias fantasmas" e vídeos do YouTube — sem depender de serviços externos
pagos.

## Por que este projeto existe

Filtros parentais tradicionais costumam depender só de listas de domínios, que
não pegam sites novos, sites mascarados ou conteúdo escondido atrás de um título
inofensivo. O Guardian combina três camadas de detecção e um conjunto de
proteções para que o filtro não seja facilmente desativado.

## Arquitetura

```mermaid
flowchart TD
    A[Extensão de navegador] -->|URL, título, texto da página| B[API local - FastAPI]
    B --> C{Lista de domínios?}
    C -->|Sim| F[Decisão: block / alert / log]
    C -->|Não| D{Palavra-chave?}
    D -->|Sim| F
    D -->|Não| E[IA local - Ollama]
    E --> F
    F -->|block grave| G[Pedido de aprovação + trava de tela]
    F --> H[Registro no histórico]
    F --> I[Aviso no celular via ntfy]
    G --> J[Página de aprovação - senha]
    J -->|aprovado| F
```

## Camadas de detecção

1. **Lista de domínios por categoria** (`backend/lists/*.txt`) — resposta
   instantânea para sites já conhecidos.
2. **Palavras-chave** (`backend/keywords.json`) — pega variações e títulos
   suspeitos mesmo em domínios desconhecidos.
3. **IA local (Ollama + Qwen 2.5)** — classifica o conteúdo da página quando as
   duas camadas acima não encontram nada. Roda 100% no computador: nenhum dado
   sai para a internet.
4. **Módulo YouTube** — o YouTube troca de vídeo sem recarregar a página; um
   script dedicado lê título, canal e descrição a cada troca.

## Proteções contra desativação

- Conta do usuário monitorado sem privilégios de administrador.
- Servidor roda como tarefa do Windows (SYSTEM), inicia no boot e se reinicia
  sozinho se for encerrado.
- Janela anônima (InPrivate) e ferramentas de desenvolvedor bloqueadas por
  política, só na conta monitorada.
- Bloqueios graves (conteúdo adulto/violento) exigem **aprovação manual do
  responsável**, com senha protegida por hash (bcrypt), e **travam a tela do
  computador** até a decisão.
- Avisos em tempo real no celular via [ntfy](https://ntfy.sh), para qualquer
  evento marcado pelo sistema.

## Privacidade por design

- Nenhum conteúdo de navegação sai do computador: a IA roda localmente.
- Os avisos levam só o domínio visitado, nunca a URL completa.
- Senha do responsável nunca é armazenada em texto puro (hash bcrypt).
- Histórico e configurações sensíveis ficam fora do controle de versão
  (`.gitignore`).

## Stack técnica

- **Backend:** Python, FastAPI, SQLite
- **IA:** Ollama (Qwen 2.5), rodando localmente
- **Extensão:** JavaScript (Manifest V3), Chrome/Edge
- **Infra doméstica:** Tarefa Agendada do Windows, políticas de registro,
  ntfy para notificações push
- **Testes:** pytest, com cobertura de regras, IA, aprovação e notificações
- **CI:** GitHub Actions

## Rodando localmente

```bash
git clone https://github.com/SEU-USUARIO/guardian.git
cd guardian
python -m venv .venv
.venv\Scripts\activate       # Windows
pip install -r requirements.txt
uvicorn backend.main:app --port 8765
```

Depois, carregue a pasta `extension/` como extensão "sem pacote" no Chrome ou
Edge (`chrome://extensions` → Modo desenvolvedor → Carregar sem pacote).

## Testes

```bash
python -m pytest -v
```

## Roadmap

- [ ] Relatório diário consolidado
- [ ] Suporte a outros navegadores (Firefox)
- [ ] Publicação da extensão em loja privada para instalação forçada por política

## Aviso

Este projeto foi feito para uso **transparente** dentro de uma família: o
responsável e o menor monitorado sabem da existência do filtro. Monitoramento
oculto de adultos pode ter implicações legais e éticas que não são o escopo
deste projeto.