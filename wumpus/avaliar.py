"""Avalia o agente em varios mapas e resume o desempenho.

Exemplos:
    python -m wumpus.avaliar mapas/*.txt
    python -m wumpus.avaliar --aleatorios 200 --semente 0

ARQUIVO FORNECIDO -- NAO MODIFIQUE.
"""

import argparse
import os
import statistics

from .agente import AgenteLogico
from .ambiente import MundoWumpus
from .simulacao import executar_episodio


def avaliar(mundos, metodo="dpll", filtrar=False, verbose=True):
    resultados = []
    for nome, mundo in mundos:
        agente = AgenteLogico(mundo.n, metodo=metodo, filtrar=filtrar)
        try:
            r = executar_episodio(mundo, agente)
            r["erro"] = None
        except Exception as e:                       # noqa: BLE001
            r = {"pontuacao": mundo.pontuacao - 1000, "passos": mundo.passos,
                 "morreu": False, "saiu": False, "ouro": False, "esgotou": False,
                 "wumpus_morto": False, "tempo": 0.0, "asks": None,
                 "erro": f"{type(e).__name__}: {e}"}
        r["mapa"] = nome
        resultados.append(r)
        if verbose:
            estado = ("ERRO " + r["erro"]) if r["erro"] else (
                "MORREU" if r["morreu"] else "ouro" if r["ouro"] else
                "esgotou passos" if r["esgotou"] else "saiu sem ouro")
            print(f"{nome:<28} {r['pontuacao']:>6}  {r['passos']:>4} passos  "
                  f"{r['tempo']:6.2f}s  {estado}")
    return resultados


def resumo(resultados):
    k = len(resultados)
    pts = [r["pontuacao"] for r in resultados]
    return {
        "episodios": k,
        "pontuacao_media": statistics.mean(pts),
        "pontuacao_desvio": statistics.pstdev(pts),
        "taxa_ouro": sum(r["ouro"] for r in resultados) / k,
        "mortes": sum(r["morreu"] for r in resultados),
        "erros": sum(r["erro"] is not None for r in resultados),
        "esgotou": sum(r["esgotou"] for r in resultados),
        "wumpus_mortos": sum(r["wumpus_morto"] for r in resultados),
        "tempo_medio": statistics.mean(r["tempo"] for r in resultados),
    }


def main():
    p = argparse.ArgumentParser(prog="python -m wumpus.avaliar", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mapas", nargs="*")
    p.add_argument("--aleatorios", type=int, default=0, help="quantos mapas aleatorios 4x4")
    p.add_argument("--semente", type=int, default=0)
    p.add_argument("--metodo", choices=["tt", "dpll"], default="dpll")
    p.add_argument("--filtrar", action="store_true")
    p.add_argument("--quieto", action="store_true", help="so o resumo")
    a = p.parse_args()

    mundos = [(os.path.basename(m), MundoWumpus.carregar(m)) for m in a.mapas]
    mundos += [(f"aleatorio-{a.semente + i}", MundoWumpus.aleatorio(semente=a.semente + i))
               for i in range(a.aleatorios)]
    if not mundos:
        p.error("informe mapas e/ou --aleatorios N")

    res = avaliar(mundos, a.metodo, a.filtrar, verbose=not a.quieto)
    print("\nResumo:")
    for k, v in resumo(res).items():
        print(f"  {k:<18} {v:.3f}" if isinstance(v, float) else f"  {k:<18} {v}")


if __name__ == "__main__":
    main()
