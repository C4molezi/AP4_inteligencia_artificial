"""Representacao do Mundo de Wumpus em logica proposicional.

Neste arquivo VOCE implementa (Etapa 1):
  * vizinhos
  * regras_da_casa
  * regras_iniciais
  * percepcao_para_sentencas

Simbolos usados (ja fornecidos abaixo):
  P(x, y)  -> ha um poco em (x, y)
  W(x, y)  -> o Wumpus esta em (x, y)
  B(x, y)  -> ha brisa em (x, y)
  S(x, y)  -> ha fedor (stench) em (x, y)
"""

from __future__ import annotations

from .logica import E, Nao, Ou, Sentenca, Simbolo, Sse, Implica  # noqa: F401


# ----------------------------------------------------------------------
# Fornecido: fabricas de simbolos
# ----------------------------------------------------------------------
def P(x: int, y: int) -> Simbolo:
    return Simbolo(f"P_{x}_{y}")


def W(x: int, y: int) -> Simbolo:
    return Simbolo(f"W_{x}_{y}")


def B(x: int, y: int) -> Simbolo:
    return Simbolo(f"B_{x}_{y}")


def S(x: int, y: int) -> Simbolo:
    return Simbolo(f"S_{x}_{y}")


def todas_as_casas(n: int) -> list:
    """Lista com as n*n casas (x, y), 1 <= x, y <= n."""
    return [(x, y) for x in range(1, n + 1) for y in range(1, n + 1)]


# ----------------------------------------------------------------------
# Etapa 1
# ----------------------------------------------------------------------
def vizinhos(x: int, y: int, n: int) -> list:
    """Casas adjacentes (acima, abaixo, esquerda, direita) a (x, y) que
    estao DENTRO da grade n x n. Diagonais NAO sao vizinhas.

    Exemplo: vizinhos(1, 1, 4) -> [(2, 1), (1, 2)]  (a ordem nao importa)
    """
    candidatos = [(x+1, y), (x-1,y), (x,y+1), (x,y-1)]

    return [
        (a,b)
        for a,b in candidatos
        if 1 <= a <= n and 1 <= b <= n
    ]



def regras_da_casa(x: int, y: int, n: int) -> list:
    """Sentencas que relacionam as percepcoes da casa (x, y) com o
    conteudo das casas vizinhas:

      * ha brisa em (x, y)  se e somente se  ha poco em alguma vizinha;
      * ha fedor em (x, y)  se e somente se  o Wumpus esta em alguma vizinha.

    Retorne uma lista de Sentencas.
    """
    casas = vizinhos(x,y,n)

    regra_brisa = Sse(
        B(x,y),
        Ou(*[P(a,b) for a,b in casas])
    )

    regra_fedor = Sse(
        S(x,y),
        Ou(*[W(a,b) for a,b in casas])
    )

    return[regra_brisa, regra_fedor]


def regras_iniciais(n: int) -> list:
    """Conhecimento que o agente tem ANTES de comecar:

      * nao ha poco em (1, 1);
      * o Wumpus nao esta em (1, 1);
      * ha PELO MENOS um Wumpus na grade;
      * ha NO MAXIMO um Wumpus na grade (para cada par de casas distintas,
        o Wumpus nao esta em ambas).

    Retorne uma lista de Sentencas.
    """
    sentencas = []
    casas = todas_as_casas(n)

    sentencas.append(Nao(P(1,1)))
    sentencas.append(Nao(W(1,1)))

    sentencas.append(Ou(*[W(x,y) for x,y in casas]))

    for i, casa1 in enumerate(casas):
        for casa2 in casas[i+1:]:
            x1,y1 = casa1
            x2,y2=casa2

            sentencas.append(Ou(Nao(W(x1,y1)), Nao(W(x2,y2))))
    return sentencas


def percepcao_para_sentencas(x: int, y: int, percepcao,
                             wumpus_vivo: bool = True) -> list:
    """Traduz o que o agente sabe ao estar VIVO na casa (x, y) com a
    `percepcao` recebida:

      * brisa ou nao brisa em (x, y);
      * fedor ou nao fedor em (x, y);
      * nao ha poco em (x, y) (senao o agente estaria morto);
      * se o Wumpus esta vivo, ele nao esta em (x, y) (pelo mesmo motivo).
        Se o Wumpus ja morreu, NAO afirme isso: o agente pode estar
        justamente na casa do Wumpus morto!

    `percepcao` tem os campos booleanos: fedor, brisa, brilho, impacto, grito.
    Retorne uma lista de Sentencas.
    """

    sentencas = []

    if percepcao.brisa:
        sentencas.append(B(x,y))
    else:
        sentencas.append(Nao(B(x,y)))

    if percepcao.fedor:
        sentencas.append(S(x,y))
    else:
        sentencas.append(Nao(S(x,y)))

    sentencas.append(Nao(P(x,y)))

    if wumpus_vivo:
        sentencas.append(Nao(W(x,y)))

    return sentencas