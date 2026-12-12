# Agente lógico no Mundo de Wumpus

Código-base do trabalho prático de CSCDIA00017 – Inteligência Artificial (UFSM-CS).
Leia o enunciado (PDF) antes de começar.

## Requisitos

Python 3.9 ou mais recente. **Nenhuma biblioteca externa** é necessária.

## Estrutura

```
wumpus/
  ambiente.py       simulador do mundo                     (fornecido)
  logica.py         sentenças proposicionais e FNC         (fornecido)
  kb.py             base de conhecimento: tell / ask       (fornecido)
  inferencia.py     tt_entails, sentencas_relevantes        <- VOCÊ (Etapas 1 e 2)
                    dpll_entails                            (fornecido)
  regras.py         regras do mundo em lógica               <- VOCÊ (Etapa 1)
  agente.py         o agente lógico                         <- VOCÊ (Etapas 2 e 3)
  visualizacao.py   desenho em texto                        (fornecido)
  simulacao.py      execução de episódios                   (fornecido)
  avaliar.py        avaliação em vários mapas               (fornecido)
  medir.py          comparação TT x DPLL                    (fornecido)
mapas/              mapas de exemplo
testes/             testes públicos
```

Procure por `TODO` nos arquivos: cada um indica a etapa a que pertence.
**Não modifique os arquivos marcados como fornecidos** — a correção usa as versões originais deles.

## Comandos (rode a partir desta pasta)

```bash
# testes (todos, ou só uma etapa)
python -m unittest -v
python -m unittest -v testes.test_etapa1

# ver o agente jogar, passo a passo
python -m wumpus mapas/aima.txt --interativo
python -m wumpus --aleatorio --semente 7

# avaliar em vários mapas
python -m wumpus.avaliar mapas/*.txt
python -m wumpus.avaliar --aleatorios 200 --semente 0 --quieto

# comparar os métodos de inferência (Etapa 2)
python -m wumpus.medir mapas/aima.txt
```

No Windows, troque `mapas/*.txt` pelos nomes dos arquivos, um a um.

## Formato dos mapas

A primeira linha do arquivo é a linha de cima da grade. `.` vazio, `P` poço, `W` Wumpus, `G` ouro.
Linhas começando com `#` são comentários. Exemplo (Figura 7.2 do livro):

```
. . . P
W G P .
. . . .
. . P .
```
