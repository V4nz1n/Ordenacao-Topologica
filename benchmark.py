"""Mini-benchmark: Kahn x DFS em DAGs aleatórios de tamanho crescente.

Mostra empiricamente que o tempo cresce de forma linear em V + E.

    python benchmark.py
    python benchmark.py --tamanhos 1000 10000 100000 --repeticoes 7
"""

from __future__ import annotations

import argparse
import csv
import gc
import statistics
import sys
import time
from pathlib import Path

from topologica.algoritmos import dfs, kahn, verificar_ordem
from topologica.gerador import gerar_dag_aleatorio
from topologica.visualizacao import gerar_svg_benchmark


def medir(funcao, grafo, repeticoes: int) -> tuple[float, list[str]]:
    """Mediana de várias execuções. O coletor de lixo do Python é desligado
    durante a medição (como faz o módulo timeit), pois ele percorre todos os
    objetos vivos — inclusive o grafo inteiro — e distorceria o tempo."""
    tempos, ordem = [], []
    for _ in range(repeticoes):
        gc.collect()
        gc.disable()
        try:
            t0 = time.perf_counter()
            ordem = funcao(grafo).ordem
            tempos.append((time.perf_counter() - t0) * 1000)
        finally:
            gc.enable()
    return statistics.median(tempos), ordem


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tamanhos", type=int, nargs="+", default=[1_000, 5_000, 10_000, 25_000, 50_000, 100_000],
                   help="números de vértices (cada grafo terá 3 arestas por vértice)")
    p.add_argument("--repeticoes", type=int, default=5)
    p.add_argument("--saida", default="resultados/benchmark")
    args = p.parse_args()

    linhas = []
    print(f"{'V':>8} {'E':>8} {'V+E':>9} {'Kahn (ms)':>10} {'DFS (ms)':>10} "
          f"{'Kahn ns/elem':>13} {'DFS ns/elem':>12}")
    for n in args.tamanhos:
        g = gerar_dag_aleatorio(n, 3 * n, semente=n)
        tk, ok = medir(kahn, g, args.repeticoes)
        td, od = medir(dfs, g, args.repeticoes)
        assert not verificar_ordem(g, ok) and not verificar_ordem(g, od), "ordem inválida!"
        total = g.num_vertices + g.num_arestas
        linha = {
            "vertices": g.num_vertices, "arestas": g.num_arestas, "v_mais_e": total,
            "kahn_ms": round(tk, 3), "dfs_ms": round(td, 3),
            "kahn_ns_por_elemento": round(tk * 1e6 / total, 1),
            "dfs_ns_por_elemento": round(td * 1e6 / total, 1),
        }
        linhas.append(linha)
        print(f"{g.num_vertices:>8} {g.num_arestas:>8} {total:>9} {tk:>10.2f} {td:>10.2f} "
              f"{linha['kahn_ns_por_elemento']:>13} {linha['dfs_ns_por_elemento']:>12}")

    saida = Path(args.saida)
    saida.mkdir(parents=True, exist_ok=True)
    with (saida / "benchmark.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0]))
        w.writeheader()
        w.writerows(linhas)
    gerar_svg_benchmark(linhas, saida / "benchmark.svg")
    print(f"\nTodas as ordens foram verificadas como válidas.")
    print("Interpretação: o número de operações é O(V + E). O custo por elemento (ns/elem) sobe um "
          "pouco nos grafos grandes por efeito de cache de memória (acessos a vértices sorteados), "
          "não por mudança na complexidade.")
    print(f"Resultados gravados na pasta {saida} (benchmark.csv, benchmark.svg)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
