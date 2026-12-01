"""Geração de grafos aleatórios para testes e benchmark."""

from __future__ import annotations

import random

from .grafo import Grafo


def gerar_dag_aleatorio(n: int, m: int, semente: int = 0) -> Grafo:
    """DAG com n vértices e (até) m arestas.

    Sorteia uma ordem "secreta" dos vértices e só cria arestas que vão de
    uma posição menor para uma maior nessa ordem — assim nunca há ciclo.
    """
    rnd = random.Random(semente)
    ids = [f"T{i:06d}" for i in range(n)]
    secreta = ids[:]
    rnd.shuffle(secreta)

    g = Grafo()
    for vid in ids:
        g.adicionar_vertice(vid, f"Atividade {vid}")

    m = min(m, n * (n - 1) // 2)
    while g.num_arestas < m:
        i, j = rnd.randrange(n), rnd.randrange(n)
        if i == j:
            continue
        if i > j:
            i, j = j, i
        g.adicionar_aresta(secreta[i], secreta[j])
    return g
