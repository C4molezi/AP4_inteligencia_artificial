"""Desenho em texto do mundo e das crencas do agente.

ARQUIVO FORNECIDO -- NAO MODIFIQUE.
"""

from __future__ import annotations

from .ambiente import Direcao

SETAS = {Direcao.LESTE: ">", Direcao.NORTE: "^", Direcao.OESTE: "<", Direcao.SUL: "v"}
LARG = 6


def _grade(n, conteudo, titulo):
    linhas = [titulo.center((LARG + 1) * n + 1 + 3)]
    sep = "   +" + ("-" * LARG + "+") * n
    linhas.append(sep)
    for y in range(n, 0, -1):
        celulas = [conteudo(x, y).center(LARG) for x in range(1, n + 1)]
        linhas.append(f"{y:>2} |" + "|".join(celulas) + "|")
        linhas.append(sep)
    linhas.append("    " + "".join(str(x).center(LARG + 1) for x in range(1, n + 1)))
    return linhas


def desenhar(mundo, agente=None) -> str:
    """Retorna uma string com o mundo real (esquerda) e, se `agente` for
    dado, as crencas dele (direita)."""
    n = mundo.n

    def real(x, y):
        s = ""
        if (x, y) in mundo.pocos:
            s += "P"
        if (x, y) == mundo.wumpus:
            s += "W" if mundo.wumpus_vivo else "w"
        if (x, y) == mundo.ouro and not mundo.tem_ouro:
            s += "G"
        if (x, y) == mundo.posicao:
            s += "A" + SETAS[mundo.direcao]
        return s

    esquerda = _grade(n, real, "MUNDO REAL")
    if agente is None:
        return "\n".join(esquerda)

    simb = {"visitada": "v", "segura": "ok", "poco": "P!", "wumpus": "W!", "?": "?"}

    def crenca(x, y):
        s = simb.get(agente.crenca(x, y), "?")
        if (x, y) == agente.posicao:
            s = "A" + SETAS[agente.direcao] + (" " + s if s != "v" else "")
        return s

    direita = _grade(n, crenca, "CRENCAS DO AGENTE")
    linhas = [f"{a}   {b}" for a, b in zip(esquerda, direita)]
    linhas.append("Legenda: P poco, W Wumpus (w morto), G ouro, A agente | "
                  "v visitada, ok segura, P!/W! provado, ? desconhecido")
    return "\n".join(linhas)
