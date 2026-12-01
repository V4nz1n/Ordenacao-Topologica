# Grupo 8 – Ordenação Topológica de Atividades Logísticas

**Trabalho Integrador – Projeto e Análise de Algoritmos**
Estudo de caso: **MidWest Logistics S/A** – Otimização de Operações Logísticas

| | |
|---|---|
| **Tema** | Planejamento de atividades com dependências |
| **Algoritmos** | Ordenação Topológica — **algoritmo de Kahn** e **busca em profundidade (DFS)** |
| **Linguagem** | Python 3 (somente biblioteca padrão, sem dependências externas) |
| **Integrantes** | Lucas Lopes, _<integrante 2>_, _<integrante 3>_, _<integrante 4>_ |
| **Vídeo no YouTube** | _<link do vídeo>_ — *PA Algoritmos – Grupo 8 – Ordenação Topológica – MidWest Logistics* |

---

## Sumário

1. [Contexto e problema](#1-contexto-e-problema)
2. [Modelagem formal](#2-modelagem-formal)
3. [Algoritmos](#3-algoritmos)
4. [Correção](#4-correção)
5. [Análise de complexidade](#5-análise-de-complexidade)
6. [Estrutura do projeto](#6-estrutura-do-projeto)
7. [Instalação e execução](#7-instalação-e-execução)
8. [Conjuntos de dados](#8-conjuntos-de-dados)
9. [Exemplos de entrada e saída](#9-exemplos-de-entrada-e-saída)
10. [Testes automáticos](#10-testes-automáticos)
11. [Mini-benchmark](#11-mini-benchmark)
12. [Limitações](#12-limitações)
13. [Atendimento aos requisitos](#13-atendimento-aos-requisitos)
14. [Referências](#14-referências)

---

## 1. Contexto e problema

A MidWest Logistics S/A é uma operadora logística fictícia que atende o Centro-Oeste brasileiro
(GO, MT, MS e DF), com Centro de Distribuição central em Anápolis-GO e hubs em Brasília, Goiânia,
Cuiabá, Campo Grande, Dourados, Rondonópolis e Sinop.

As operações da empresa envolvem etapas que só podem ser executadas depois da conclusão de outras —
por exemplo, uma mercadoria precisa ser **recebida** e **conferida** antes de ser **armazenada** ou
**separada** para entrega. A empresa precisa de uma **sequência válida de execução** das atividades
que respeite todas as dependências e precisa saber quando isso é impossível (dependência circular).

O problema é modelado como um **Grafo Direcionado Acíclico (DAG)** e resolvido por **Ordenação Topológica**.

## 2. Modelagem formal

**Entrada**

- Um conjunto de atividades `V` (arquivo `atividades.csv`: `id,atividade`).
- Um conjunto de dependências `E ⊆ V × V` (arquivo `dependencias.csv`: `atividade_anterior,atividade_posterior`).
  A aresta `u → v` significa: *u precisa terminar antes de v começar*.

**Saída**

- Uma sequência `v₁, v₂, …, vₙ` contendo cada atividade exatamente uma vez, **ou**
- a informação de que não existe ordenação válida, acompanhada de um ciclo `c₁ → c₂ → … → c₁` que a impede.

**Restrição**

- Para toda dependência `(u, v) ∈ E`: `posição(u) < posição(v)`.

**Objetivo**

- Encontrar qualquer sequência que satisfaça a restrição (problema de *viabilidade*, não de otimização).
  Como extra, o programa calcula as **etapas paralelas**: o menor número de etapas sequenciais em que as
  atividades podem ser agrupadas, executando em paralelo as atividades de uma mesma etapa.

**Representação**: grafo direcionado com **listas de adjacência** (`topologica/grafo.py`), espaço `O(V + E)`.

## 3. Algoritmos

Os dois algoritmos foram implementados pelo grupo em `topologica/algoritmos.py`, sem bibliotecas de grafos.

### 3.1 Algoritmo de Kahn (1962)

Executa repetidamente uma atividade sem pré-requisitos pendentes (grau de entrada 0) e a “remove” do grafo,
decrementando o grau de entrada das atividades que dependiam dela.

```
KAHN(G):
    para cada v em V: grau[v] ← nº de arestas que chegam em v
    fila ← todos os v com grau[v] = 0
    ordem ← []
    enquanto fila não vazia:
        u ← remove da frente da fila
        ordem.adiciona(u)
        para cada v em adj[u]:
            grau[v] ← grau[v] − 1
            se grau[v] = 0: fila.adiciona(v)
    se |ordem| < |V|:
        retorna "CICLO" (as atividades com grau > 0 estão bloqueadas)
    retorna ordem
```

### 3.2 Busca em profundidade – DFS (Tarjan, 1976)

Cada vértice recebe uma cor: **BRANCO** (não visitado), **CINZA** (em processamento, está na pilha) e
**PRETO** (finalizado). Um vértice só é finalizado depois que todos os seus sucessores foram finalizados;
por isso, a **ordem inversa de finalização** é topológica. Encontrar uma aresta para um vértice **CINZA**
(*aresta de retorno*) indica ciclo.

```
DFS-TOPOLÓGICA(G):
    para cada v em V: cor[v] ← BRANCO
    finalizados ← []
    para cada v em V com cor[v] = BRANCO:
        VISITA(v)
    retorna inverso(finalizados)

VISITA(u):
    cor[u] ← CINZA
    para cada v em adj[u]:
        se cor[v] = CINZA: retorna "CICLO" (aresta de retorno u → v)
        se cor[v] = BRANCO: VISITA(v)
    cor[u] ← PRETO
    finalizados.adiciona(u)
```

A implementação é **iterativa** (pilha explícita), para não estourar o limite de recursão do Python
em grafos grandes, e reconstrói o ciclo a partir da pilha quando encontra a aresta de retorno.

### 3.3 Funcionalidades auxiliares

- **`verificar_ordem`** – confere, de forma independente do algoritmo, se uma sequência respeita todas as
  dependências (sem repetidas, sem faltantes, sem desconhecidas e sem dependência violada).
- **`encontrar_ciclo`** – devolve um ciclo concreto (`[A3, A4, A6, A7, A3]`) para explicar ao usuário por que
  a ordenação é impossível.
- **`etapas_paralelas`** – Kahn “por camadas”: agrupa as atividades em etapas que podem ocorrer simultaneamente.
- **Visualização SVG** (`topologica/visualizacao.py`) – desenha o grafo em colunas (etapas), numera a ordem de
  execução encontrada e destaca o ciclo em vermelho. Abre em qualquer navegador.

### 3.4 Kahn × DFS

| Aspecto | Kahn | DFS |
|---|---|---|
| Ideia | remove vértices de grau de entrada 0 | ordem inversa de finalização |
| Detecção de ciclo | sobram vértices com grau > 0 | encontra aresta para vértice CINZA |
| Informação no ciclo | quais atividades ficaram bloqueadas | a aresta exata que fecha o ciclo |
| Ordem produzida | “em largura”, natural para cronogramas | “em profundidade” |
| Etapas paralelas | extensão direta (por camadas) | não diretamente |
| Tempo / espaço | `O(V + E)` / `O(V + E)` | `O(V + E)` / `O(V + E)` |

As ordens produzidas podem ser **diferentes e ambas válidas**: um DAG pode ter várias ordenações topológicas.

## 4. Correção

**Por que a ordem produzida é válida**

- *Kahn*: uma atividade só entra na fila quando seu grau de entrada chega a 0, isto é, quando **todos** os
  seus pré-requisitos já foram colocados na ordem. Logo, para toda aresta `u → v`, `u` aparece antes de `v`.
- *DFS*: para toda aresta `u → v`, quando ela é examinada `v` é BRANCO (será visitado e finalizado antes de
  `u`) ou PRETO (já finalizado). Não pode ser CINZA, pois isso seria um ciclo. Assim `v` termina antes de `u`,
  e na ordem invertida `u` vem antes de `v`.

Além da prova, o programa **verifica cada resultado** com `verificar_ordem` e imprime
`Verificação: 7/7 dependências respeitadas — ordem VÁLIDA.`

**Por que não existe ordenação topológica quando há ciclo**

Suponha o ciclo `c₁ → c₂ → … → cₖ → c₁`. Uma ordenação válida exigiria
`pos(c₁) < pos(c₂) < … < pos(cₖ) < pos(c₁)`, ou seja, `pos(c₁) < pos(c₁)` — contradição.
Na prática: *Armazenamento* depende de *Despacho*, que depende de *Carregamento*, que depende de
*Separação*, que depende de *Armazenamento*; nenhuma dessas atividades pode ser a primeira.
No Kahn isso aparece como atividades cujo grau de entrada **nunca chega a 0**; na DFS, como uma **aresta de retorno**.

## 5. Análise de complexidade

Seja `V` o número de atividades e `E` o número de dependências.

| Operação | Tempo | Espaço adicional | Justificativa |
|---|---|---|---|
| Leitura dos CSV e montagem do grafo | `O(V + E)` | `O(V + E)` | uma inserção por linha; conjunto de arestas para detectar duplicatas em `O(1)` |
| Cálculo dos graus de entrada | `O(V + E)` | `O(V)` | percorre cada lista de adjacência uma vez |
| **Kahn** | `O(V + E)` | `O(V)` | cada vértice entra/sai da fila uma vez; cada aresta é decrementada uma vez |
| **DFS** | `O(V + E)` | `O(V)` | cada vértice muda de cor 2 vezes; o iterador de vizinhos retoma de onde parou, então cada aresta é vista uma vez |
| Verificação da ordem | `O(V + E)` | `O(V)` | mapa posição de cada vértice + uma checagem por aresta |
| Etapas paralelas | `O(V + E)` | `O(V)` | Kahn por camadas |

Espaço total: `O(V + E)` (dominado pelo próprio grafo). Ambos os algoritmos são **ótimos assintoticamente**,
pois qualquer algoritmo precisa ler todas as atividades e dependências ao menos uma vez.
O [mini-benchmark](#11-mini-benchmark) confirma empiricamente o crescimento linear.

## 6. Estrutura do projeto

```
grupo8-ordenacao-topologica/
├── main.py                  # programa principal (CLI)
├── benchmark.py             # mini-benchmark Kahn x DFS
├── topologica/
│   ├── grafo.py             # classe Grafo (listas de adjacência) e leitura dos CSV
│   ├── algoritmos.py        # Kahn, DFS, verificação, ciclo, etapas paralelas
│   ├── gerador.py           # gerador de DAGs aleatórios (testes e benchmark)
│   └── visualizacao.py      # geração de SVG do grafo e do benchmark
├── dados/
│   ├── pequeno/             # dataset do enunciado (8 atividades, 7 dependências)
│   ├── medio/               # 24 atividades, 28 dependências
│   └── ciclo/               # dataset do enunciado + dependência circular A7 → A3
├── resultados/              # saídas geradas (txt, json, csv, svg)
│   ├── pequeno/  medio/  ciclo/  benchmark/
└── tests/
    └── test_topologica.py   # 15 testes automáticos (unittest)
```

## 7. Instalação e execução

**Requisitos**: Python 3.9 ou superior (desenvolvido e testado com Python 3.14). Não há dependências externas.

```bash
git clone <url-do-repositorio>
cd grupo8-ordenacao-topologica
```

**Executar um cenário** (pasta com `atividades.csv` e `dependencias.csv`):

```bash
python main.py dados/pequeno              # dataset do enunciado
python main.py dados/medio                # dataset médio
python main.py dados/ciclo --passos       # dependência circular, com passo a passo
```

**Opções**

| Opção | Descrição |
|---|---|
| `cenario` | pasta com `atividades.csv` e `dependencias.csv` |
| `--atividades ARQ` `--dependencias ARQ` | usar arquivos CSV quaisquer (informar os dois juntos) |
| `-a, --algoritmo {kahn,dfs,ambos}` | algoritmo a executar (padrão: `ambos`, com comparação) |
| `-p, --passos` | exibe o passo a passo da execução (útil para explicação didática) |
| `-s, --saida PASTA` | pasta dos resultados (padrão: `resultados/<cenário>`) |
| `--sem-arquivos` | apenas imprime no terminal, sem gravar arquivos |

Exemplos:

```bash
python main.py dados/medio --algoritmo kahn --passos
python main.py --atividades meu/atividades.csv --dependencias meu/dependencias.csv
```

**Arquivos gerados** em `resultados/<cenário>/`:

| Arquivo | Conteúdo |
|---|---|
| `execucao.txt` | cópia da saída do terminal |
| `resultado.json` | ordem, validade, ciclo, atividades bloqueadas, aresta de retorno, tempos e etapas |
| `ordem.csv` | `posicao,id,atividade,etapa_paralela` (apenas quando não há ciclo) |
| `grafo.svg` | grafo de dependências com a ordem de execução numerada ou o ciclo em vermelho |

**Testes e benchmark**

```bash
python -m unittest -v
python benchmark.py
```

## 8. Conjuntos de dados

| Cenário | Atividades | Dependências | Finalidade |
|---|---:|---:|---|
| `dados/pequeno` | 8 | 7 | dataset sugerido no enunciado; pode ser resolvido manualmente |
| `dados/medio` | 24 | 28 | operação completa do CD (recepção, WMS, picking, NF-e, MDF-e, entrega, faturamento) com dois fluxos que se encontram |
| `dados/ciclo` | 8 | 8 | dataset do enunciado + `A7 → A3` (*Despacho → Armazenamento*), criando dependência circular |

Formato dos arquivos:

```csv
# atividades.csv
id,atividade
A1,Recebimento da mercadoria
A2,Conferencia
...

# dependencias.csv
atividade_anterior,atividade_posterior
A1,A2
A2,A3
...
```

A leitura valida os dados: colunas obrigatórias ausentes, `id` vazio, atividade duplicada ou dependência
que referencia atividade inexistente geram mensagem de erro com o número da linha. Linhas em branco e
dependências repetidas são ignoradas.

## 9. Exemplos de entrada e saída

### 9.1 Cenário pequeno (enunciado)

Dependências: `A1→A2→A3→A4→A6→A7→A8` e `A5→A6`.

```
--- Algoritmo de Kahn ---
Passo a passo:
  Graus de entrada: A1=0, A2=1, A3=1, A4=1, A5=0, A6=2, A7=1, A8=1
  Fila inicial (grau 0): [A1, A5]
    1. executa A1; libera: A2; fila: [A5, A2]
    2. executa A5; libera: -; fila: [A2]
    3. executa A2; libera: A3; fila: [A3]
    ...
    8. executa A8; libera: -; fila: []

Sequência válida de execução:
  Pos  ID  Atividade
    1  A1  Recebimento da mercadoria
    2  A5  Emissao de documentos
    3  A2  Conferencia
    4  A3  Armazenamento
    5  A4  Separacao de pedidos
    6  A6  Carregamento
    7  A7  Despacho
    8  A8  Entrega ao cliente
Verificação: 7/7 dependências respeitadas — ordem VÁLIDA.

--- Comparação ---
Kahn: A1 -> A5 -> A2 -> A3 -> A4 -> A6 -> A7 -> A8
DFS : A5 -> A1 -> A2 -> A3 -> A4 -> A6 -> A7 -> A8
As ordens são diferentes, mas ambas são válidas: um DAG pode ter várias ordenações topológicas.

--- Etapas paralelas ---
  Etapa  1: A1 (Recebimento da mercadoria), A5 (Emissao de documentos)
  Etapa  2: A2 (Conferencia)
  ...
  Etapa  7: A8 (Entrega ao cliente)
Número mínimo de etapas sequenciais: 7
```

Interpretação: a *Emissão de documentos* (A5) não depende de nada e pode ser feita em paralelo ao
recebimento; o *Carregamento* (A6) é o ponto onde os dois fluxos se encontram.

![Grafo do cenário pequeno](resultados/pequeno/grafo.svg)

### 9.2 Cenário médio

24 atividades distribuídas em **17 etapas sequenciais**; as etapas 1 a 5 e 11 têm atividades que podem
ocorrer em paralelo (ex.: etapa 4 — *Conferência física*, *Conferência fiscal* e *Roteirização*).
Saída completa em [`resultados/medio/execucao.txt`](resultados/medio/execucao.txt).

![Grafo do cenário médio](resultados/medio/grafo.svg)

### 9.3 Cenário com dependência circular

```
--- Algoritmo de Kahn ---
  Fila vazia com 5 atividade(s) ainda bloqueada(s): A3 (grau 1), A4 (grau 1), A6 (grau 1), A7 (grau 1), A8 (grau 1)

RESULTADO: NÃO existe ordenação topológica válida — há dependência circular.
Atividades executadas antes do bloqueio: A1, A5, A2
Atividades bloqueadas (grau de entrada nunca chegou a 0): A3, A4, A6, A7, A8
Ciclo encontrado: A3 -> A4 -> A6 -> A7 -> A3
  (Armazenamento -> Separacao de pedidos -> Carregamento -> Despacho -> Armazenamento)

--- Busca em profundidade (DFS) ---
              A7 -> A3: A3 ainda está em processamento => aresta de retorno, CICLO A3 -> A4 -> A6 -> A7 -> A3

RESULTADO: NÃO existe ordenação topológica válida — há dependência circular.
Aresta de retorno detectada: A7 -> A3 (A3 ainda estava em processamento).
```

![Grafo do cenário com ciclo](resultados/ciclo/grafo.svg)

## 10. Testes automáticos

`tests/test_topologica.py` contém **15 testes** (`python -m unittest -v`), todos passando:

- cenários `pequeno`, `medio` e `ciclo` com os dois algoritmos;
- etapas paralelas do cenário pequeno;
- casos de borda: grafo vazio, vértices isolados, auto-laço (`A → A`), ciclo de dois vértices;
- validação de dados: dependência para atividade inexistente, atividade duplicada, aresta repetida;
- `verificar_ordem` rejeitando ordem que viola dependência e ordem incompleta;
- DAGs aleatórios gerados com semente (ordem sempre válida) e inserção de aresta de retorno (ciclo sempre detectado e reconstruído corretamente).

## 11. Mini-benchmark

`python benchmark.py` gera DAGs aleatórios com `V` vértices e `E = 3V` arestas, mede a mediana de 5
execuções de cada algoritmo (com o coletor de lixo desligado durante a medição) e verifica todas as ordens.

| V | E | V + E | Kahn (ms) | DFS (ms) | Kahn ns/elem | DFS ns/elem |
|---:|---:|---:|---:|---:|---:|---:|
| 1 000 | 3 000 | 4 000 | 1,00 | 0,78 | 249 | 195 |
| 5 000 | 15 000 | 20 000 | 5,47 | 3,83 | 274 | 191 |
| 10 000 | 30 000 | 40 000 | 13,18 | 15,51 | 330 | 388 |
| 25 000 | 75 000 | 100 000 | 43,73 | 34,43 | 437 | 344 |
| 50 000 | 150 000 | 200 000 | 140,31 | 91,29 | 702 | 456 |
| 100 000 | 300 000 | 400 000 | 388,62 | 227,14 | 972 | 568 |

O tempo cresce aproximadamente de forma linear em `V + E`. O leve aumento do custo por elemento nos grafos
grandes se deve a efeitos de cache de memória (acessos a vértices sorteados), não a mudança de complexidade.
Os valores dependem da máquina; resultados em [`resultados/benchmark/`](resultados/benchmark/).

![Benchmark](resultados/benchmark/benchmark.svg)

## 12. Limitações

- **Ordem não única**: o algoritmo devolve *uma* ordenação válida, não todas; também não escolhe a “melhor”
  segundo algum critério de negócio (prioridade, prazo, custo).
- **Sem durações nem recursos**: as etapas paralelas indicam o que *pode* ocorrer ao mesmo tempo, mas não
  consideram duração das atividades, caminho crítico (CPM/PERT) nem limite de equipes/docas/veículos.
- **Um ciclo por vez**: quando há dependências circulares, o programa mostra um ciclo; pode haver outros,
  que só aparecerão após corrigir o primeiro.
- **Grafo estático**: alterações nas dependências exigem reexecutar o algoritmo (não há ordenação incremental).
- **Visualização**: o SVG fica pouco legível para grafos com centenas de atividades; para esses casos,
  usar `ordem.csv` e `resultado.json`.

## 13. Atendimento aos requisitos

| # | Requisito do enunciado | Onde |
|---|---|---|
| 1 | Representar as atividades por um grafo direcionado | `topologica/grafo.py` (`Grafo`) |
| 2 | Representar as dependências entre atividades | arestas `u → v` lidas de `dependencias.csv` |
| 3 | Ordenação Topológica por DFS ou Kahn | **ambos**: `kahn()` e `dfs()` em `topologica/algoritmos.py` |
| 4 | Exibir sequência válida de execução | tabela “Sequência válida de execução” + `ordem.csv` |
| 5 | Verificar se as dependências foram respeitadas | `verificar_ordem()` → “7/7 dependências respeitadas” |
| 6 | Identificar a existência de ciclos | Kahn (grau residual) e DFS (aresta de retorno) + `encontrar_ciclo()` |
| 7 | Demonstrar comportamento com dependência circular | `python main.py dados/ciclo --passos` |
| 8 | Explicar por que não há ordenação com ciclos | [Seção 4](#4-correção) |
| 9 | Analisar complexidade temporal e espacial | [Seção 5](#5-análise-de-complexidade) + benchmark |
| ★ | Desafio: representação gráfica destacando a ordem | `grafo.svg` em cada pasta de `resultados/` |

**Bônus**: comparação Kahn × DFS, mini-benchmark com até 400 mil elementos, visualização SVG, etapas
paralelas, modo passo a passo e interface de linha de comando para seleção de parâmetros.

## 14. Referências

- CORMEN, Thomas H.; LEISERSON, Charles E.; RIVEST, Ronald L.; STEIN, Clifford. *Introduction to Algorithms*. MIT Press. (Cap. “Elementary Graph Algorithms” – DFS e ordenação topológica.)
- KLEINBERG, Jon; TARDOS, Éva. *Algorithm Design*. Pearson. (Seção 3.6 – DAGs e ordenação topológica.)
- SEDGEWICK, Robert; WAYNE, Kevin. *Algorithms*. Addison-Wesley. (Seção 4.2 – Directed Graphs.)
- TARJAN, Robert E. *Data Structures and Network Algorithms*. SIAM.
- KAHN, Arthur B. Topological sorting of large networks. *Communications of the ACM*, v. 5, n. 11, p. 558–562, 1962.
- TARJAN, Robert E. Edge-disjoint spanning trees and depth-first search. *Acta Informatica*, v. 6, p. 171–185, 1976.
- Documentação oficial do Python 3: módulos `csv`, `collections.deque`, `argparse`, `unittest`.
