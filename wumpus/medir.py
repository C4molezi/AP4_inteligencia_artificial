"""Compara o custo da inferencia: TT-Entails x DPLL, com e sem filtro.

Roda o agente (com DPLL) num mapa, registra todas as consultas ASK feitas
e depois refaz cada consulta com as quatro configuracoes. Consultas com
mais de --limite simbolos NAO sao executadas com TT (seriam 2^n modelos!):
elas aparecem como "puladas".

Exemplo:
    python -m wumpus.medir mapas/aima.txt
    python -m wumpus.medir mapas/aima.txt --limite 20

ARQUIVO FORNECIDO -- NAO MODIFIQUE.
"""

import argparse
import statistics
import time

from .agente import AgenteLogico
from .ambiente import MundoWumpus
from .inferencia import dpll_entails, sentencas_relevantes, tt_entails
from .simulacao import executar_episodio


def _num_simbolos(sentencas, consulta):
    s = set(consulta.simbolos())
    for x in sentencas:
        s |= x.simbolos()
    return len(s)


def main():
    p = argparse.ArgumentParser(prog="python -m wumpus.medir", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mapa")
    p.add_argument("--limite", type=int, default=18,
                   help="maximo de simbolos para tentar TT (padrao 18)")
    a = p.parse_args()

    mundo = MundoWumpus.carregar(a.mapa)
    agente = AgenteLogico(mundo.n, metodo="dpll")
    agente.kb.registro = []
    executar_episodio(mundo, agente)
    consultas = agente.kb.registro
    print(f"{len(consultas)} consultas registradas.\n")

    configs = [("TT sem filtro", "tt", False), ("TT com filtro", "tt", True),
               ("DPLL sem filtro", "dpll", False), ("DPLL com filtro", "dpll", True)]
    print(f"{'configuracao':<17} {'executadas':>10} {'puladas':>8} "
          f"{'simb. medio':>11} {'simb. max':>9} {'tempo total':>12} {'divergencias':>12}")
    for nome, metodo, filtrar in configs:
        tempos, simbs, puladas, diverg = [], [], 0, 0
        for sentencas, consulta, resposta in consultas:
            sent = sentencas_relevantes(list(sentencas), consulta) if filtrar else list(sentencas)
            k = _num_simbolos(sent, consulta)
            simbs.append(k)
            if metodo == "tt" and k > a.limite:
                puladas += 1
                continue
            t0 = time.perf_counter()
            r = tt_entails(sent, consulta) if metodo == "tt" else dpll_entails(sent, consulta)
            tempos.append(time.perf_counter() - t0)
            diverg += (r != resposta)
        print(f"{nome:<17} {len(tempos):>10} {puladas:>8} {statistics.mean(simbs):>11.1f} "
              f"{max(simbs):>9} {sum(tempos):>11.3f}s {diverg:>12}")
    print("\n(\"divergencias\" deve ser 0: todas as configuracoes devem concordar.)")


if __name__ == "__main__":
    main()
