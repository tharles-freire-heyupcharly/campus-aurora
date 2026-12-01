"""Instância compartilhada do Jinja2Templates (evita import circular entre
main.py e os routers) + globais usados só pelo layout (menu lateral e ícones).

Nada aqui muda o comportamento das rotas: é apenas apresentação.
"""
import functools
import os
import re

from fastapi.templating import Jinja2Templates
from markupsafe import Markup

TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "templates")
# Ícones Tabler (MIT), versão fixada e servida localmente — ver a LICENSE na pasta.
ICONES_DIR = os.path.join(os.path.dirname(__file__), "static", "vendor", "tabler-icons-3.34.0")

templates = Jinja2Templates(directory=TEMPLATES_DIR)


@functools.lru_cache(maxsize=None)
def _svg(nome: str) -> str:
    if not re.fullmatch(r"[a-z0-9-]+", nome):
        return ""
    try:
        with open(os.path.join(ICONES_DIR, f"{nome}.svg"), encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def icone(nome: str, classe: str = "") -> Markup:
    """Ícone Tabler inline (herda a cor do texto). Ex.: {{ icone('school') }}"""
    svg = _svg(nome)
    if classe:
        svg = svg.replace('class="icon ', f'class="icon {classe} ', 1)
    # Decorativo: o texto ao lado já diz o que é.
    svg = svg.replace("<svg", '<svg aria-hidden="true" focusable="false"', 1)
    return Markup(svg.replace("\n", " "))


# Menu lateral: um item por sistema (mesmas rotas de main.SURFACES).
MENU = [
    {"path": "/", "nome": "Início", "detalhe": None, "icone": "home"},
    {"path": "/surfaces/chat", "nome": "Aurora Assist", "detalhe": "chat simples", "icone": "message-chatbot"},
    {"path": "/surfaces/rag", "nome": "Acervo Aurora", "detalhe": "RAG", "icone": "books"},
    {"path": "/surfaces/agent", "nome": "Agenda Lab", "detalhe": "agente", "icone": "calendar-event"},
    {"path": "/surfaces/multiagent", "nome": "Comitê de Bolsas", "detalhe": "multi-agente", "icone": "users-group"},
    {"path": "/surfaces/pipeline", "nome": "Notebook do grupo", "detalhe": "pipeline de código", "icone": "notebook"},
    {"path": "/surfaces/api-exposed", "nome": "API do Histórico", "detalhe": "API exposta", "icone": "api"},
]
ICONE_POR_ROTA = {item["path"]: item["icone"] for item in MENU}
# "Sistema 1", "Sistema 2"... na mesma ordem do menu (Início fica de fora).
NUMERO_POR_ROTA = {item["path"]: i for i, item in enumerate(MENU) if i}

templates.env.globals.update(icone=icone, menu=MENU, icone_por_rota=ICONE_POR_ROTA,
                             numero_por_rota=NUMERO_POR_ROTA)


def _versao_estatico() -> str:
    """Hash do CSS/JS do app: vai na URL (?v=...) para o navegador baixar a
    versão nova sempre que o arquivo mudar, em vez de usar a cópia em cache."""
    import hashlib
    import os
    base = os.path.join(os.path.dirname(__file__), "static")
    h = hashlib.sha256()
    for nome in ("app.css", "app.js"):
        try:
            with open(os.path.join(base, nome), "rb") as f:
                h.update(f.read())
        except OSError:
            pass
    return h.hexdigest()[:10]


templates.env.globals["versao_estatico"] = _versao_estatico()
