"""Grupo 8 – Ordenação Topológica de Atividades Logísticas (MidWest Logistics S/A).

Exemplos:
    python main.py dados/pequeno
    python main.py dados/medio --algoritmo kahn --passos
    python main.py dados/ciclo --passos
    python main.py --atividades meu/atividades.csv --dependencias meu/dependencias.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

from topologica.algoritmos import Resultado, dfs, etapas_paralelas, kahn, verificar_ordem
from topologica.grafo import Grafo, carregar_grafo
from topologica.visualizacao import gerar_svg_grafo

ALGORITMOS = {"kahn": kahn, "dfs": dfs}


def executar(grafo: Grafo, chave: str, com_passos: bool) -> tuple[Resultado, float]:
    """Executa o algoritmo medindo o tempo (sem o custo de registrar passos)."""
    t0 = time.perf_counter()
    resultado = ALGORITMOS[chave](grafo)
    ms = (time.perf_counter() - t0) * 1000
    if com_passos:
        resultado = ALGORITMOS[chave](grafo, registrar_passos=True)
    return resultado, ms


def relatorio_algoritmo(grafo: Grafo, r: Resultado, ms: float, com_passos: bool) -> list[str]:
    L = [f"--- {'Algoritmo de Kahn' if r.algoritmo == 'Kahn' else 'Busca em profundidade (DFS)'} ---"]
    if com_passos and r.passos:
        L.append("Passo a passo:")
        L += ["  " + p for p in r.passos]
        L.append("")

    if r.tem_ciclo:
        L.append("RESULTADO: NÃO existe ordenação topológica válida — há dependência circular.")
        if r.aresta_retorno:
            u, v = r.aresta_retorno
            L.append(f"Aresta de retorno detectada: {u} -> {v} ({v} ainda estava em processamento).")
        else:
            L.append(f"Atividades executadas antes do bloqueio: {', '.join(r.ordem) or '-'}")
            L.append("Atividades bloqueadas (grau de entrada nunca chegou a 0): "
                     + ", ".join(r.bloqueadas))
        L.append("Ciclo encontrado: " + " -> ".join(r.ciclo))
        L.append("  (" + " -> ".join(grafo.nome(v) for v in r.ciclo) + ")")
    else:
        w = max((len(v) for v in r.ordem), default=2)
        L.append("Sequência válida de execução:")
        L.append(f"  {'Pos':>3}  {'ID':<{w}}  Atividade")
        for i, v in enumerate(r.ordem, 1):
            L.append(f"  {i:>3}  {v:<{w}}  {grafo.nome(v)}")
        problemas = verificar_ordem(grafo, r.ordem)
        if problemas:
            L.append("Verificação: ORDEM INVÁLIDA!")
            L += ["  - " + p for p in problemas]
        else:
            L.append(f"Verificação: {grafo.num_arestas}/{grafo.num_arestas} dependências "
                     f"respeitadas — ordem VÁLIDA.")
    L.append(f"Tempo de execução: {ms:.3f} ms")
    L.append("")
    return L


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    p = argparse.ArgumentParser(
        description="Ordenação topológica de atividades logísticas (Kahn e DFS).")
    p.add_argument("cenario", nargs="?",
                   help="pasta com atividades.csv e dependencias.csv (ex.: dados/pequeno)")
    p.add_argument("--atividades", help="caminho do CSV de atividades (id,atividade)")
    p.add_argument("--dependencias",
                   help="caminho do CSV de dependências (atividade_anterior,atividade_posterior)")
    p.add_argument("-a", "--algoritmo", choices=["kahn", "dfs", "ambos"], default="ambos")
    p.add_argument("-p", "--passos", action="store_true", help="mostra o passo a passo")
    p.add_argument("-s", "--saida", help="pasta para os resultados (padrão: resultados/<cenário>)")
    p.add_argument("--sem-arquivos", action="store_true", help="não grava arquivos de resultado")
    args = p.parse_args(argv)

    if args.atividades or args.dependencias:
        if not (args.atividades and args.dependencias):
            p.error("informe --atividades e --dependencias juntos")
        arq_a, arq_d = Path(args.atividades), Path(args.dependencias)
        nome = arq_a.parent.name or "personalizado"
    elif args.cenario:
        pasta = Path(args.cenario)
        arq_a, arq_d = pasta / "atividades.csv", pasta / "dependencias.csv"
        nome = pasta.name
    else:
        p.error("informe a pasta do cenário (ex.: dados/pequeno) ou --atividades/--dependencias")

    try:
        grafo = carregar_grafo(arq_a, arq_d)
    except (OSError, ValueError) as e:
        print(f"Erro ao ler os dados: {e}", file=sys.stderr)
        return 2

    chaves = ["kahn", "dfs"] if args.algoritmo == "ambos" else [args.algoritmo]
    resultados = {c: executar(grafo, c, args.passos) for c in chaves}

    L = ["=" * 72,
         "Grupo 8 – Ordenação Topológica | MidWest Logistics S/A",
         "=" * 72,
         f"Cenário: {nome}  ({grafo.num_vertices} atividades, {grafo.num_arestas} dependências)",
         f"Arquivos: {arq_a} | {arq_d}",
         ""]
    for c in chaves:
        L += relatorio_algoritmo(grafo, *resultados[c], args.passos)

    tem_ciclo = any(r.tem_ciclo for r, _ in resultados.values())
    etapas = [] if tem_ciclo else etapas_paralelas(grafo)

    if len(chaves) == 2:
        (rk, tk), (rd, td) = resultados["kahn"], resultados["dfs"]
        L.append("--- Comparação ---")
        if tem_ciclo:
            L.append("Os dois algoritmos detectaram a dependência circular.")
        else:
            L.append("Kahn: " + " -> ".join(rk.ordem))
            L.append("DFS : " + " -> ".join(rd.ordem))
            if rk.ordem == rd.ordem:
                L.append("Os dois algoritmos produziram a mesma ordem.")
            else:
                L.append("As ordens são diferentes, mas ambas são válidas: um DAG pode ter "
                         "várias ordenações topológicas.")
        L.append(f"Tempo: Kahn {tk:.3f} ms | DFS {td:.3f} ms (ambos O(V + E))")
        L.append("")

    if etapas:
        L.append("--- Etapas paralelas (atividades na mesma etapa podem ocorrer ao mesmo tempo) ---")
        for i, etapa in enumerate(etapas, 1):
            L.append(f"  Etapa {i:>2}: " + ", ".join(f"{v} ({grafo.nome(v)})" for v in etapa))
        L.append(f"Número mínimo de etapas sequenciais: {len(etapas)}")
        L.append("")

    texto = "\n".join(L)
    print(texto)

    if not args.sem_arquivos:
        saida = Path(args.saida) if args.saida else Path("resultados") / nome
        saida.mkdir(parents=True, exist_ok=True)
        (saida / "execucao.txt").write_text(texto + "\n", encoding="utf-8")

        etapa_de = {v: i + 1 for i, e in enumerate(etapas) for v in e}
        principal = resultados[chaves[0]][0]
        if not principal.tem_ciclo:
            with (saida / "ordem.csv").open("w", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                w.writerow(["posicao", "id", "atividade", "etapa_paralela"])
                for i, v in enumerate(principal.ordem, 1):
                    w.writerow([i, v, grafo.nome(v), etapa_de.get(v, "")])

        dados_json = {
            "cenario": nome,
            "atividades": grafo.num_vertices,
            "dependencias": grafo.num_arestas,
            "resultados": {
                c: {
                    "ordem_valida": not r.tem_ciclo and not verificar_ordem(grafo, r.ordem),
                    "ordem": r.ordem,
                    "tem_ciclo": r.tem_ciclo,
                    "ciclo": r.ciclo,
                    "bloqueadas": r.bloqueadas,
                    "aresta_retorno": list(r.aresta_retorno) if r.aresta_retorno else None,
                    "tempo_ms": round(ms, 4),
                }
                for c, (r, ms) in resultados.items()
            },
            "etapas_paralelas": etapas,
        }
        (saida / "resultado.json").write_text(
            json.dumps(dados_json, ensure_ascii=False, indent=2), encoding="utf-8")

        ciclo = next((r.ciclo for r, _ in resultados.values() if r.tem_ciclo), [])
        ordem = [] if ciclo else principal.ordem
        gerar_svg_grafo(grafo, ordem, ciclo, saida / "grafo.svg",
                        titulo=f"MidWest Logistics – cenário '{nome}'")
        print(f"Resultados gravados na pasta {saida} "
              f"(execucao.txt, resultado.json, {'ordem.csv, ' if not principal.tem_ciclo else ''}grafo.svg)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
