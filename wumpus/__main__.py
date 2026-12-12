"""Roda o agente num mapa, mostrando passo a passo.

Exemplos:
    python -m wumpus mapas/aima.txt
    python -m wumpus mapas/aima.txt --interativo
    python -m wumpus --aleatorio --semente 7
    python -m wumpus mapas/aima.txt --metodo tt --filtrar

ARQUIVO FORNECIDO -- NAO MODIFIQUE.
"""

import argparse

from .agente import AgenteLogico
from .ambiente import MundoWumpus
from .simulacao import executar_episodio
from .visualizacao import desenhar


def main():
    p = argparse.ArgumentParser(prog="python -m wumpus", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mapa", nargs="?", help="arquivo do mapa")
    p.add_argument("--aleatorio", action="store_true", help="gera um mapa aleatorio 4x4")
    p.add_argument("--semente", type=int, default=None)
    p.add_argument("--metodo", choices=["tt", "dpll"], default="dpll")
    p.add_argument("--filtrar", action="store_true", help="usa sentencas_relevantes")
    p.add_argument("--interativo", action="store_true", help="ENTER a cada passo")
    p.add_argument("--pausa", type=float, default=0.0)
    p.add_argument("--silencioso", action="store_true", help="mostra so o resultado")
    a = p.parse_args()

    if a.aleatorio:
        mundo = MundoWumpus.aleatorio(semente=a.semente)
    elif a.mapa:
        mundo = MundoWumpus.carregar(a.mapa)
    else:
        p.error("informe um mapa ou --aleatorio")

    agente = AgenteLogico(mundo.n, metodo=a.metodo, filtrar=a.filtrar)
    if not a.silencioso:
        print(desenhar(mundo))
    r = executar_episodio(mundo, agente, mostrar=not a.silencioso,
                          pausa=a.pausa, interativo=a.interativo)
    print("\nResultado:", ", ".join(f"{k}={v:.3f}" if isinstance(v, float) else f"{k}={v}"
                                  for k, v in r.items()))


if __name__ == "__main__":
    main()
