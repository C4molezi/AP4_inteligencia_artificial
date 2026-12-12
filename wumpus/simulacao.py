"""Execucao de episodios.

ARQUIVO FORNECIDO -- NAO MODIFIQUE.
"""

from __future__ import annotations

import time

from .ambiente import MundoWumpus
from .visualizacao import desenhar


def executar_episodio(mundo: MundoWumpus, agente, max_passos: int = 200,
                      mostrar: bool = False, pausa: float = 0.0,
                      interativo: bool = False) -> dict:
    """Roda um episodio ate o agente sair, morrer ou atingir `max_passos`.

    mostrar:    imprime o mundo e as crencas a cada passo;
    pausa:      segundos de espera entre passos (com mostrar=True);
    interativo: espera ENTER a cada passo.
    """
    percepcao = mundo.percepcao()
    inicio = time.perf_counter()
    while not mundo.terminado and mundo.passos < max_passos:
        acao = agente.proxima_acao(percepcao)
        if mostrar:
            print(f"\nPasso {mundo.passos + 1}: percepcao {percepcao} -> acao {acao.name}")
        percepcao = mundo.executar(acao)
        if mostrar:
            print(desenhar(mundo, agente))
            if interativo:
                input("[ENTER para continuar]")
            elif pausa:
                time.sleep(pausa)
    return {
        "pontuacao": mundo.pontuacao,
        "passos": mundo.passos,
        "morreu": mundo.morreu,
        "saiu": mundo.saiu,
        "ouro": mundo.tem_ouro and mundo.saiu,
        "wumpus_morto": not mundo.wumpus_vivo,
        "esgotou": not mundo.terminado,
        "tempo": time.perf_counter() - inicio,
        "asks": getattr(getattr(agente, "kb", None), "num_asks", None),
    }
