"""Testes automáticos. Execute na raiz do projeto:  python -m unittest -v"""

import random
import unittest
from pathlib import Path

from topologica.algoritmos import dfs, etapas_paralelas, kahn, verificar_ordem
from topologica.gerador import gerar_dag_aleatorio
from topologica.grafo import Grafo, carregar_cenario

DADOS = Path(__file__).resolve().parent.parent / "dados"
ALGORITMOS = (kahn, dfs)


def grafo_de(vertices, arestas):
    g = Grafo()
    for v in vertices:
        g.adicionar_vertice(v)
    for u, v in arestas:
        g.adicionar_aresta(u, v)
    return g


def ciclo_valido(g, ciclo):
    return len(ciclo) >= 2 and ciclo[0] == ciclo[-1] and all(
        g.tem_aresta(u, v) for u, v in zip(ciclo, ciclo[1:]))


class TestCenarios(unittest.TestCase):
    def test_pequeno(self):
        g = carregar_cenario(DADOS / "pequeno")
        self.assertEqual((g.num_vertices, g.num_arestas), (8, 7))
        self.assertEqual(kahn(g).ordem, ["A1", "A5", "A2", "A3", "A4", "A6", "A7", "A8"])
        for alg in ALGORITMOS:
            r = alg(g)
            self.assertFalse(r.tem_ciclo)
            self.assertEqual(verificar_ordem(g, r.ordem), [])

    def test_medio(self):
        g = carregar_cenario(DADOS / "medio")
        for alg in ALGORITMOS:
            r = alg(g)
            self.assertFalse(r.tem_ciclo)
            self.assertEqual(verificar_ordem(g, r.ordem), [])

    def test_ciclo(self):
        g = carregar_cenario(DADOS / "ciclo")
        for alg in ALGORITMOS:
            r = alg(g)
            self.assertTrue(r.tem_ciclo)
            self.assertTrue(ciclo_valido(g, r.ciclo))
            self.assertEqual(set(r.ciclo), {"A3", "A4", "A6", "A7"})
        rk = kahn(g)
        self.assertEqual(rk.ordem, ["A1", "A5", "A2"])
        self.assertEqual(rk.bloqueadas, ["A3", "A4", "A6", "A7", "A8"])
        self.assertEqual(dfs(g).aresta_retorno, ("A7", "A3"))

    def test_etapas_pequeno(self):
        g = carregar_cenario(DADOS / "pequeno")
        self.assertEqual(etapas_paralelas(g),
                         [["A1", "A5"], ["A2"], ["A3"], ["A4"], ["A6"], ["A7"], ["A8"]])


class TestCasosLimite(unittest.TestCase):
    def test_grafo_vazio(self):
        for alg in ALGORITMOS:
            r = alg(Grafo())
            self.assertEqual((r.ordem, r.tem_ciclo), ([], False))

    def test_vertices_isolados(self):
        g = grafo_de(["X", "Y", "Z"], [])
        for alg in ALGORITMOS:
            self.assertEqual(sorted(alg(g).ordem), ["X", "Y", "Z"])

    def test_auto_laco(self):
        g = grafo_de(["A"], [("A", "A")])
        for alg in ALGORITMOS:
            r = alg(g)
            self.assertTrue(r.tem_ciclo)
            self.assertEqual(r.ciclo, ["A", "A"])

    def test_ciclo_de_dois(self):
        g = grafo_de(["A", "B", "C"], [("C", "A"), ("A", "B"), ("B", "A")])
        for alg in ALGORITMOS:
            r = alg(g)
            self.assertTrue(r.tem_ciclo)
            self.assertTrue(ciclo_valido(g, r.ciclo))

    def test_dependencia_inexistente(self):
        g = grafo_de(["A"], [])
        with self.assertRaises(ValueError):
            g.adicionar_aresta("A", "Z")

    def test_atividade_duplicada(self):
        g = grafo_de(["A"], [])
        with self.assertRaises(ValueError):
            g.adicionar_vertice("A")

    def test_aresta_repetida_ignorada(self):
        g = grafo_de(["A", "B"], [("A", "B"), ("A", "B")])
        self.assertEqual(g.num_arestas, 1)


class TestVerificacao(unittest.TestCase):
    def setUp(self):
        self.g = carregar_cenario(DADOS / "pequeno")

    def test_ordem_que_viola_dependencia(self):
        ordem = ["A2", "A1", "A5", "A3", "A4", "A6", "A7", "A8"]
        problemas = verificar_ordem(self.g, ordem)
        self.assertEqual(len(problemas), 1)
        self.assertIn("A1 -> A2", problemas[0])

    def test_ordem_incompleta(self):
        self.assertTrue(verificar_ordem(self.g, ["A1", "A2"]))


class TestAleatorios(unittest.TestCase):
    def test_dags_aleatorios(self):
        for semente in range(40):
            n = 5 + semente * 3
            g = gerar_dag_aleatorio(n, 2 * n, semente)
            for alg in ALGORITMOS:
                r = alg(g)
                self.assertFalse(r.tem_ciclo)
                self.assertEqual(verificar_ordem(g, r.ordem), [])

    def test_aresta_de_retorno_cria_ciclo(self):
        rnd = random.Random(42)
        for semente in range(40):
            g = gerar_dag_aleatorio(30, 60, semente)
            ordem = kahn(g).ordem
            i, j = sorted(rnd.sample(range(30), 2))
            g.adicionar_aresta(ordem[j], ordem[i])     # aponta "para trás" na ordem
            # só é ciclo se existir caminho ordem[i] ~> ordem[j]; os dois algoritmos
            # precisam concordar e, se acharem ciclo, ele deve ser real
            rk, rd = kahn(g), dfs(g)
            self.assertEqual(rk.tem_ciclo, rd.tem_ciclo)
            for r in (rk, rd):
                if r.tem_ciclo:
                    self.assertTrue(ciclo_valido(g, r.ciclo))
                else:
                    self.assertEqual(verificar_ordem(g, r.ordem), [])


if __name__ == "__main__":
    unittest.main()
