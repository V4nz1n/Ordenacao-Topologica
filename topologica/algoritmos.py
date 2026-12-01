"""Ordenação topológica: algoritmo de Kahn e busca em profundidade (DFS).

Ambos rodam em tempo O(V + E) e espaço O(V + E), onde V é o número de
atividades e E o número de dependências.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field

from .grafo import Grafo


@dataclass
class Resultado:
    algoritmo: str
    ordem: list[str]                       # ordem topológica (parcial se houver ciclo no Kahn)
    tem_ciclo: bool
    ciclo: list[str] = field(default_factory=list)        # ex.: [A3, A4, A6, A7, A3]
    bloqueadas: list[str] = field(default_factory=list)   # atividades que não puderam ser ordenadas
    aresta_retorno: tuple[str, str] | None = None         # aresta que fechou o ciclo (DFS)
    passos: list[str] = field(default_factory=list)       # registro didático da execução


def graus_de_entrada(grafo: Grafo) -> dict[str, int]:
    """Quantas dependências (pré-requisitos) cada atividade tem. O(V + E)."""
    grau = {v: 0 for v in grafo.adj}
    for u in grafo.adj:
        for v in grafo.adj[u]:
            grau[v] += 1
    return grau


# --------------------------------------------------------------------- Kahn
def kahn(grafo: Grafo, registrar_passos: bool = False) -> Resultado:
    """Algoritmo de Kahn (1962).

    Repetidamente executa uma atividade sem pré-requisitos pendentes
    (grau de entrada 0) e a "remove" do grafo, decrementando o grau de
    entrada das atividades que dependiam dela.
    Se sobrar atividade com grau > 0, existe um ciclo.
    """
    passos: list[str] = []
    grau = graus_de_entrada(grafo)                                   # O(V + E)
    fila = deque(v for v in grafo.adj if grau[v] == 0)               # O(V)

    if registrar_passos:
        passos.append("Graus de entrada: " + ", ".join(f"{v}={g}" for v, g in grau.items()))
        passos.append(f"Fila inicial (grau 0): [{', '.join(fila)}]")

    ordem: list[str] = []
    while fila:                                    # cada vértice entra/sai da fila uma vez: O(V)
        u = fila.popleft()
        ordem.append(u)
        liberadas = []
        for v in grafo.adj[u]:                     # cada aresta é olhada uma vez: O(E)
            grau[v] -= 1
            if grau[v] == 0:
                fila.append(v)
                liberadas.append(v)
        if registrar_passos:
            passos.append(
                f"{len(ordem):>3}. executa {u}; libera: {', '.join(liberadas) or '-'}; "
                f"fila: [{', '.join(fila)}]"
            )

    if len(ordem) < grafo.num_vertices:
        bloqueadas = [v for v in grafo.adj if grau[v] > 0]
        if registrar_passos:
            passos.append(
                f"Fila vazia com {len(bloqueadas)} atividade(s) ainda bloqueada(s): "
                + ", ".join(f"{v} (grau {grau[v]})" for v in bloqueadas)
            )
        return Resultado("Kahn", ordem, True, encontrar_ciclo(grafo), bloqueadas, passos=passos)

    return Resultado("Kahn", ordem, False, passos=passos)


# ---------------------------------------------------------------------- DFS
BRANCO, CINZA, PRETO = 0, 1, 2   # não visitado / em processamento / finalizado


def dfs(grafo: Grafo, registrar_passos: bool = False) -> Resultado:
    """Ordenação topológica por busca em profundidade (Tarjan, 1976).

    Um vértice só é finalizado (PRETO) depois que todos os seus sucessores
    foram finalizados; logo, a ordem reversa de finalização é topológica.
    Encontrar uma aresta para um vértice CINZA (ainda na pilha) significa
    que existe um caminho de volta para ele: um ciclo.

    Implementação iterativa (pilha explícita) para não estourar o limite de
    recursão do Python em grafos grandes.
    """
    passos: list[str] = []
    cor = {v: BRANCO for v in grafo.adj}
    finalizados: list[str] = []

    for origem in grafo.adj:
        if cor[origem] != BRANCO:
            continue
        cor[origem] = CINZA
        pilha = [(origem, iter(grafo.adj[origem]))]
        if registrar_passos:
            passos.append(f"Nova busca a partir de {origem}")

        while pilha:
            u, vizinhos = pilha[-1]
            desceu = False
            for v in vizinhos:                     # o iterador retoma de onde parou: O(E) no total
                if cor[v] == BRANCO:
                    cor[v] = CINZA
                    pilha.append((v, iter(grafo.adj[v])))
                    if registrar_passos:
                        passos.append(f"{'  ' * (len(pilha) - 1)}{u} -> {v}: visita {v}")
                    desceu = True
                    break
                if cor[v] == CINZA:                # aresta de retorno => ciclo
                    caminho = [x for x, _ in pilha]
                    ciclo = caminho[caminho.index(v):] + [v]
                    if registrar_passos:
                        passos.append(
                            f"{'  ' * len(pilha)}{u} -> {v}: {v} ainda está em processamento "
                            f"=> aresta de retorno, CICLO {' -> '.join(ciclo)}"
                        )
                    return Resultado("DFS", [], True, ciclo, ciclo[:-1], (u, v), passos)
            if not desceu:
                pilha.pop()
                cor[u] = PRETO
                finalizados.append(u)
                if registrar_passos:
                    passos.append(f"{'  ' * len(pilha)}{u} finalizado (posição {len(finalizados)})")

    ordem = finalizados[::-1]
    if registrar_passos:
        passos.append("Ordem topológica = ordem de finalização invertida")
    return Resultado("DFS", ordem, False, passos=passos)


# ------------------------------------------------------------ utilidades
def encontrar_ciclo(grafo: Grafo) -> list[str]:
    """Retorna um ciclo [v1, v2, ..., v1] ou [] se o grafo é acíclico."""
    return dfs(grafo).ciclo


def verificar_ordem(grafo: Grafo, ordem: list[str]) -> list[str]:
    """Confere se `ordem` é uma ordenação topológica válida. O(V + E).

    Retorna a lista de problemas encontrados (vazia = ordem válida).
    """
    problemas: list[str] = []
    conjunto = set(ordem)
    if len(conjunto) != len(ordem):
        problemas.append("há atividades repetidas na ordem")
    faltando = [v for v in grafo.adj if v not in conjunto]
    if faltando:
        problemas.append(f"atividades ausentes da ordem: {', '.join(faltando)}")
    extras = [v for v in conjunto if v not in grafo.adj]
    if extras:
        problemas.append(f"atividades desconhecidas na ordem: {', '.join(sorted(extras))}")

    posicao = {v: i for i, v in enumerate(ordem)}
    for u, v in grafo.arestas():
        if u in posicao and v in posicao and posicao[u] > posicao[v]:
            problemas.append(
                f"dependência {u} -> {v} violada ({u} na posição {posicao[u] + 1}, "
                f"{v} na posição {posicao[v] + 1})"
            )
    return problemas


def etapas_paralelas(grafo: Grafo) -> list[list[str]]:
    """Agrupa as atividades em etapas: tudo de uma etapa pode ser feito em
    paralelo, pois só depende de etapas anteriores (Kahn por camadas).
    Atividades presas em ciclos não aparecem. O(V + E)."""
    grau = graus_de_entrada(grafo)
    atual = [v for v in grafo.adj if grau[v] == 0]
    etapas: list[list[str]] = []
    while atual:
        etapas.append(atual)
        proxima = []
        for u in atual:
            for v in grafo.adj[u]:
                grau[v] -= 1
                if grau[v] == 0:
                    proxima.append(v)
        atual = proxima
    return etapas
