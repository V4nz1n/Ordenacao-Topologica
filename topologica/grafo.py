"""Representação do grafo de atividades e leitura dos arquivos CSV."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterator


class Grafo:
    """Grafo direcionado representado por listas de adjacência.

    Cada vértice é uma atividade logística. Uma aresta ``u -> v`` significa
    "a atividade u precisa terminar antes de a atividade v começar".

    Espaço ocupado: O(V + E).
    """

    def __init__(self) -> None:
        self.descricao: dict[str, str] = {}      # id -> nome da atividade
        self.adj: dict[str, list[str]] = {}      # id -> atividades que dependem dele
        self._arestas: set[tuple[str, str]] = set()

    # ------------------------------------------------------------------ montagem
    def adicionar_vertice(self, vid: str, descricao: str = "") -> None:
        if vid in self.adj:
            raise ValueError(f"atividade duplicada: {vid}")
        self.descricao[vid] = descricao
        self.adj[vid] = []

    def adicionar_aresta(self, u: str, v: str) -> None:
        for x in (u, v):
            if x not in self.adj:
                raise ValueError(f"a dependência {u} -> {v} usa uma atividade inexistente: {x!r}")
        if (u, v) in self._arestas:
            return  # dependência repetida no arquivo: ignorada
        self._arestas.add((u, v))
        self.adj[u].append(v)

    # ----------------------------------------------------------------- consultas
    @property
    def vertices(self) -> list[str]:
        return list(self.adj)

    def arestas(self) -> list[tuple[str, str]]:
        return [(u, v) for u in self.adj for v in self.adj[u]]

    def tem_aresta(self, u: str, v: str) -> bool:
        return (u, v) in self._arestas

    @property
    def num_vertices(self) -> int:
        return len(self.adj)

    @property
    def num_arestas(self) -> int:
        return len(self._arestas)

    def nome(self, vid: str) -> str:
        return self.descricao.get(vid, "")


# --------------------------------------------------------------------- leitura
def _ler_csv(caminho: Path, colunas: list[str]) -> Iterator[tuple[int, list[str]]]:
    with caminho.open(encoding="utf-8-sig", newline="") as f:
        leitor = csv.DictReader(f)
        leitor.fieldnames = [c.strip() for c in (leitor.fieldnames or [])]
        faltando = [c for c in colunas if c not in leitor.fieldnames]
        if faltando:
            raise ValueError(f"{caminho}: colunas obrigatórias ausentes: {', '.join(faltando)}")
        for num_linha, linha in enumerate(leitor, start=2):
            valores = [(linha.get(c) or "").strip() for c in colunas]
            if not any(valores):
                continue  # linha em branco
            yield num_linha, valores


def carregar_grafo(arq_atividades: str | Path, arq_dependencias: str | Path) -> Grafo:
    """Monta o grafo a partir de atividades.csv (id,atividade) e
    dependencias.csv (atividade_anterior,atividade_posterior)."""
    arq_atividades, arq_dependencias = Path(arq_atividades), Path(arq_dependencias)
    grafo = Grafo()

    for n, (vid, nome) in _ler_csv(arq_atividades, ["id", "atividade"]):
        if not vid:
            raise ValueError(f"{arq_atividades}, linha {n}: id vazio")
        try:
            grafo.adicionar_vertice(vid, nome)
        except ValueError as e:
            raise ValueError(f"{arq_atividades}, linha {n}: {e}") from None

    for n, (u, v) in _ler_csv(arq_dependencias, ["atividade_anterior", "atividade_posterior"]):
        try:
            grafo.adicionar_aresta(u, v)
        except ValueError as e:
            raise ValueError(f"{arq_dependencias}, linha {n}: {e}") from None

    return grafo


def carregar_cenario(pasta: str | Path) -> Grafo:
    """Carrega <pasta>/atividades.csv e <pasta>/dependencias.csv."""
    pasta = Path(pasta)
    return carregar_grafo(pasta / "atividades.csv", pasta / "dependencias.csv")
