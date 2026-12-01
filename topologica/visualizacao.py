"""Geração de imagens SVG (sem dependências externas).

- gerar_svg_grafo: desenha as atividades em colunas (etapas), numera a ordem
  de execução encontrada e destaca em vermelho um eventual ciclo.
- gerar_svg_benchmark: gráfico de linhas tempo x tamanho da entrada.

Arquivos .svg abrem em qualquer navegador.
"""

from __future__ import annotations

from html import escape
from pathlib import Path

from .algoritmos import etapas_paralelas
from .grafo import Grafo

LARG, ALT = 160, 58          # tamanho de cada caixa
ESP_X, ESP_Y = 210, 86       # espaçamento entre colunas / linhas
MARGEM, TOPO = 40, 150

AZUL, AZUL_CLARO = "#2b5fb4", "#e8f0fe"
VERMELHO, VERMELHO_CLARO = "#c62828", "#fde8e8"
CINZA, CINZA_CLARO = "#757575", "#eeeeee"
TEXTO = "#202124"


def _abreviar(texto: str, n: int) -> str:
    return texto if len(texto) <= n else texto[: n - 1] + "…"


def _layout(grafo: Grafo) -> tuple[dict[str, tuple[int, int]], int, int]:
    """Posição (coluna, linha) de cada atividade. Coluna = etapa paralela;
    atividades presas em ciclo vão para colunas extras, uma em cada."""
    etapas = etapas_paralelas(grafo)
    pos: dict[str, tuple[int, int]] = {}
    for c, etapa in enumerate(etapas):
        for r, v in enumerate(etapa):
            pos[v] = (c, r)
    restantes = [v for v in grafo.adj if v not in pos]
    for i, v in enumerate(restantes):
        pos[v] = (len(etapas) + i, 0)
    ncols = len(etapas) + len(restantes)
    nlinhas = max((len(e) for e in etapas), default=1)
    return pos, max(ncols, 1), nlinhas


def gerar_svg_grafo(grafo: Grafo, ordem: list[str], ciclo: list[str], caminho: str | Path,
                    titulo: str = "Dependências entre atividades") -> None:
    pos, ncols, nlinhas = _layout(grafo)
    largura = max(MARGEM * 2 + (ncols - 1) * ESP_X + LARG, 900)
    altura_grafo = TOPO + (nlinhas - 1) * ESP_Y + ALT

    posicao_na_ordem = {v: i + 1 for i, v in enumerate(ordem)} if ordem else {}
    no_ciclo = set(ciclo)
    arestas_ciclo = set(zip(ciclo, ciclo[1:]))

    def xy(v: str) -> tuple[float, float]:
        c, r = pos[v]
        return MARGEM + c * ESP_X, TOPO + r * ESP_Y

    # texto do rodapé (ordem ou ciclo), quebrado em linhas de 10 itens
    if ciclo:
        rodape_titulo = "Dependência circular encontrada — não existe ordenação topológica:"
        itens = ciclo
        cor_rodape = VERMELHO
    else:
        rodape_titulo = "Ordem de execução encontrada:"
        itens = ordem
        cor_rodape = TEXTO
    linhas_rodape = [" → ".join(itens[i:i + 10]) for i in range(0, len(itens), 10)] or ["-"]
    altura = altura_grafo + 70 + 22 * len(linhas_rodape) + 40

    s: list[str] = []
    s.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
             f'viewBox="0 0 {largura} {altura}" font-family="Segoe UI, Arial, sans-serif">')
    s.append(f'<rect width="100%" height="100%" fill="white"/>')
    s.append("<defs>")
    for nome, cor in (("seta", "#5f6368"), ("seta-ciclo", VERMELHO)):
        s.append(f'<marker id="{nome}" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="8" '
                 f'markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" '
                 f'fill="{cor}"/></marker>')
    s.append("</defs>")
    s.append(f'<text x="{MARGEM}" y="34" font-size="20" font-weight="bold" fill="{TEXTO}">'
             f'{escape(titulo)}</text>')
    s.append(f'<text x="{MARGEM}" y="58" font-size="13" fill="#5f6368">'
             f'{grafo.num_vertices} atividades, {grafo.num_arestas} dependências. '
             f'Colunas = etapas (atividades da mesma coluna podem ocorrer em paralelo). '
             f'Número no círculo = posição na ordem.</text>')

    # arestas (desenhadas antes das caixas)
    for u, v in grafo.arestas():
        xu, yu = xy(u)
        xv, yv = xy(v)
        destaque = (u, v) in arestas_ciclo
        cor = VERMELHO if destaque else "#9aa0a6"
        marcador = "seta-ciclo" if destaque else "seta"
        espessura = 2.5 if destaque else 1.4
        if pos[v][0] > pos[u][0]:   # aresta "para frente"
            x1, y1, x2, y2 = xu + LARG, yu + ALT / 2, xv, yv + ALT / 2
            dx = (x2 - x1) / 2
            d = f"M{x1},{y1} C{x1 + dx},{y1} {x2 - dx},{y2} {x2},{y2}"
        else:                        # aresta de retorno (só existe se há ciclo): arco por cima
            x1, y1, x2, y2 = xu + LARG / 2, yu, xv + LARG / 2, yv
            h = 60 + 8 * abs(pos[u][0] - pos[v][0])
            d = f"M{x1},{y1} C{x1},{y1 - h} {x2},{y2 - h} {x2},{y2}"
        s.append(f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="{espessura}" '
                 f'marker-end="url(#{marcador})"/>')

    # caixas
    for v in grafo.adj:
        x, y = xy(v)
        if v in no_ciclo:
            borda, fundo = VERMELHO, VERMELHO_CLARO
        elif posicao_na_ordem and v not in posicao_na_ordem:
            borda, fundo = CINZA, CINZA_CLARO
        elif not posicao_na_ordem and ciclo:
            borda, fundo = CINZA, CINZA_CLARO
        else:
            borda, fundo = AZUL, AZUL_CLARO
        s.append(f'<rect x="{x}" y="{y}" width="{LARG}" height="{ALT}" rx="8" fill="{fundo}" '
                 f'stroke="{borda}" stroke-width="1.8"/>')
        s.append(f'<text x="{x + 10}" y="{y + 22}" font-size="14" font-weight="bold" '
                 f'fill="{TEXTO}">{escape(v)}</text>')
        s.append(f'<text x="{x + 10}" y="{y + 43}" font-size="11" fill="{TEXTO}">'
                 f'{escape(_abreviar(grafo.nome(v), 26))}</text>')
        s.append(f'<title>{escape(v)} – {escape(grafo.nome(v))}</title>')
        if v in posicao_na_ordem:
            cx, cy = x + LARG - 16, y + 16
            s.append(f'<circle cx="{cx}" cy="{cy}" r="12" fill="{borda}"/>')
            s.append(f'<text x="{cx}" y="{cy + 4}" font-size="11" font-weight="bold" fill="white" '
                     f'text-anchor="middle">{posicao_na_ordem[v]}</text>')

    # rodapé
    y = altura_grafo + 60
    s.append(f'<text x="{MARGEM}" y="{y}" font-size="14" font-weight="bold" fill="{cor_rodape}">'
             f'{escape(rodape_titulo)}</text>')
    for i, linha in enumerate(linhas_rodape):
        s.append(f'<text x="{MARGEM}" y="{y + 24 + 22 * i}" font-size="13" fill="{cor_rodape}">'
                 f'{escape(linha)}</text>')
    s.append("</svg>")

    Path(caminho).write_text("\n".join(s), encoding="utf-8")


def gerar_svg_benchmark(linhas: list[dict], caminho: str | Path) -> None:
    """linhas: dicts com chaves 'v_mais_e', 'kahn_ms', 'dfs_ms'."""
    L, A = 760, 460
    esq, dir_, topo, base = 80, 30, 60, 70
    pw, ph = L - esq - dir_, A - topo - base
    xmax = max(l["v_mais_e"] for l in linhas) * 1.05
    ymax = max(max(l["kahn_ms"], l["dfs_ms"]) for l in linhas) * 1.15

    def px(x: float) -> float:
        return esq + x / xmax * pw

    def py(y: float) -> float:
        return topo + ph - y / ymax * ph

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{L}" height="{A}" '
         f'viewBox="0 0 {L} {A}" font-family="Segoe UI, Arial, sans-serif">',
         '<rect width="100%" height="100%" fill="white"/>',
         f'<text x="{esq}" y="30" font-size="18" font-weight="bold">Tempo de execução x tamanho '
         f'do grafo (V + E)</text>']
    for i in range(6):   # grade e rótulos
        yv, xv = ymax * i / 5, xmax * i / 5
        s.append(f'<line x1="{esq}" y1="{py(yv)}" x2="{esq + pw}" y2="{py(yv)}" stroke="#e0e0e0"/>')
        s.append(f'<text x="{esq - 8}" y="{py(yv) + 4}" font-size="11" text-anchor="end">'
                 f'{yv:.0f}</text>')
        s.append(f'<text x="{px(xv)}" y="{topo + ph + 18}" font-size="11" text-anchor="middle">'
                 f'{xv / 1000:.0f}k</text>')
    s.append(f'<line x1="{esq}" y1="{topo + ph}" x2="{esq + pw}" y2="{topo + ph}" stroke="#444"/>')
    s.append(f'<line x1="{esq}" y1="{topo}" x2="{esq}" y2="{topo + ph}" stroke="#444"/>')
    s.append(f'<text x="{esq + pw / 2}" y="{A - 20}" font-size="12" text-anchor="middle">'
             f'V + E (vértices + arestas)</text>')
    s.append(f'<text x="20" y="{topo + ph / 2}" font-size="12" text-anchor="middle" '
             f'transform="rotate(-90 20 {topo + ph / 2})">tempo (ms)</text>')

    for chave, nome, cor, ly in (("kahn_ms", "Kahn", AZUL, topo + 10), ("dfs_ms", "DFS", "#e8710a", topo + 30)):
        pts = " ".join(f"{px(l['v_mais_e'])},{py(l[chave])}" for l in linhas)
        s.append(f'<polyline points="{pts}" fill="none" stroke="{cor}" stroke-width="2.5"/>')
        for l in linhas:
            s.append(f'<circle cx="{px(l["v_mais_e"])}" cy="{py(l[chave])}" r="4" fill="{cor}"/>')
        s.append(f'<rect x="{esq + 20}" y="{ly - 9}" width="14" height="4" fill="{cor}"/>')
        s.append(f'<text x="{esq + 40}" y="{ly - 4}" font-size="12">{nome}</text>')
    s.append("</svg>")
    Path(caminho).write_text("\n".join(s), encoding="utf-8")
