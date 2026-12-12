"""Simulador do Mundo de Wumpus.

ARQUIVO FORNECIDO -- NAO MODIFIQUE.

Convencoes
----------
* A grade tem n x n casas. Coordenadas (x, y), com x = coluna e y = linha,
  ambas comecando em 1. A casa (1, 1) e o canto inferior esquerdo.
* O agente comeca em (1, 1), olhando para o LESTE, com uma flecha.
* Ha exatamente um Wumpus e exatamente um ouro. A casa (1, 1) nunca tem
  poco nem Wumpus.

Pontuacao
---------
* -1 por acao executada;
* -10 adicional ao atirar a flecha;
* -1000 se o agente morrer (cair num poco ou entrar na casa do Wumpus vivo);
* +1000 se o agente SAIR da caverna (em (1, 1)) carregando o ouro.
"""

from __future__ import annotations

import random
from collections import namedtuple
from enum import Enum


class Direcao(Enum):
    LESTE = (1, 0)
    NORTE = (0, 1)
    OESTE = (-1, 0)
    SUL = (0, -1)

    @property
    def dx(self) -> int:
        return self.value[0]

    @property
    def dy(self) -> int:
        return self.value[1]

    def esquerda(self) -> "Direcao":
        ordem = [Direcao.LESTE, Direcao.NORTE, Direcao.OESTE, Direcao.SUL]
        return ordem[(ordem.index(self) + 1) % 4]

    def direita(self) -> "Direcao":
        ordem = [Direcao.LESTE, Direcao.NORTE, Direcao.OESTE, Direcao.SUL]
        return ordem[(ordem.index(self) - 1) % 4]


class Acao(Enum):
    AVANCAR = "avancar"
    VIRAR_ESQUERDA = "virar_esquerda"
    VIRAR_DIREITA = "virar_direita"
    PEGAR = "pegar"
    ATIRAR = "atirar"
    SAIR = "sair"


class Percepcao(namedtuple("Percepcao", "fedor brisa brilho impacto grito")):
    """Vetor de percepcoes: cinco booleanos."""

    def __str__(self) -> str:
        nomes = [c for c in self._fields if getattr(self, c)]
        return "[" + ", ".join(nomes) + "]" if nomes else "[nada]"


class MundoWumpus:
    """Um episodio do Mundo de Wumpus.

    O agente NAO deve acessar os atributos deste objeto: ele so recebe as
    percepcoes devolvidas por `percepcao()` e `executar()`.
    """

    def __init__(self, n: int, pocos, wumpus, ouro):
        self.n = n
        self.pocos = set(pocos)
        self.wumpus = tuple(wumpus)
        self.ouro = tuple(ouro)
        self._validar()

        self.posicao = (1, 1)
        self.direcao = Direcao.LESTE
        self.tem_flecha = True
        self.tem_ouro = False
        self.wumpus_vivo = True
        self.pontuacao = 0
        self.passos = 0
        self.terminado = False
        self.morreu = False
        self.saiu = False
        self._impacto = False
        self._grito = False

    # ------------------------------------------------------------------
    # Construcao
    # ------------------------------------------------------------------
    def _validar(self) -> None:
        dentro = lambda c: 1 <= c[0] <= self.n and 1 <= c[1] <= self.n
        casas = list(self.pocos) + [self.wumpus, self.ouro]
        if not all(dentro(c) for c in casas):
            raise ValueError("Elemento fora da grade.")
        if (1, 1) in self.pocos or self.wumpus == (1, 1):
            raise ValueError("A casa (1, 1) deve ser livre.")
        if self.ouro in self.pocos or self.ouro == self.wumpus:
            raise ValueError("O ouro deve estar numa casa sem poco e sem Wumpus.")
        if self.wumpus in self.pocos:
            raise ValueError("O Wumpus nao pode estar num poco.")

    @classmethod
    def carregar(cls, caminho: str) -> "MundoWumpus":
        """Le um mapa em texto. A primeira linha do arquivo e a linha de cima
        (y = n). Cada casa e um caractere: '.', 'P' (poco), 'W' (Wumpus) ou
        'G' (ouro). Espacos sao ignorados; linhas comecando com '#' tambem."""
        with open(caminho, encoding="utf-8") as f:
            linhas = [l.replace(" ", "").strip() for l in f
                      if l.strip() and not l.lstrip().startswith("#")]
        n = len(linhas)
        if any(len(l) != n for l in linhas):
            raise ValueError(f"{caminho}: o mapa deve ser quadrado.")
        pocos, wumpus, ouro = set(), None, None
        for i, linha in enumerate(linhas):
            y = n - i
            for j, c in enumerate(linha):
                x = j + 1
                if c == "P":
                    pocos.add((x, y))
                elif c == "W":
                    wumpus = (x, y)
                elif c == "G":
                    ouro = (x, y)
                elif c != ".":
                    raise ValueError(f"{caminho}: caractere invalido {c!r}.")
        if wumpus is None or ouro is None:
            raise ValueError(f"{caminho}: o mapa precisa de um 'W' e um 'G'.")
        return cls(n, pocos, wumpus, ouro)

    @classmethod
    def aleatorio(cls, n: int = 4, prob_poco: float = 0.2,
                  semente=None) -> "MundoWumpus":
        """Gera um mundo aleatorio como no livro (cada casa, exceto (1, 1),
        tem poco com probabilidade `prob_poco`)."""
        rng = random.Random(semente)
        casas = [(x, y) for x in range(1, n + 1) for y in range(1, n + 1)
                 if (x, y) != (1, 1)]
        pocos = {c for c in casas if rng.random() < prob_poco}
        livres = [c for c in casas if c not in pocos]
        if len(livres) < 2:            # caso extremo: remove um poco
            pocos.pop()
            livres = [c for c in casas if c not in pocos]
        wumpus = rng.choice(livres)
        ouro = rng.choice([c for c in livres if c != wumpus])
        return cls(n, pocos, wumpus, ouro)

    # ------------------------------------------------------------------
    # Dinamica
    # ------------------------------------------------------------------
    def vizinhos(self, x: int, y: int):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 1 <= x + dx <= self.n and 1 <= y + dy <= self.n:
                yield (x + dx, y + dy)

    def percepcao(self) -> Percepcao:
        x, y = self.posicao
        viz = list(self.vizinhos(x, y))
        return Percepcao(
            fedor=self.wumpus in viz,   # o fedor continua apos a morte
            brisa=any(v in self.pocos for v in viz),
            brilho=(self.posicao == self.ouro and not self.tem_ouro),
            impacto=self._impacto,
            grito=self._grito,
        )

    def executar(self, acao: Acao) -> Percepcao:
        if self.terminado:
            raise RuntimeError("O episodio ja terminou.")
        if not isinstance(acao, Acao):
            raise TypeError(f"Acao invalida: {acao!r}")
        self.passos += 1
        self.pontuacao -= 1
        self._impacto = False
        self._grito = False

        if acao is Acao.AVANCAR:
            x, y = self.posicao
            nx, ny = x + self.direcao.dx, y + self.direcao.dy
            if 1 <= nx <= self.n and 1 <= ny <= self.n:
                self.posicao = (nx, ny)
                if self.posicao in self.pocos or (
                        self.posicao == self.wumpus and self.wumpus_vivo):
                    self.morreu = True
                    self.terminado = True
                    self.pontuacao -= 1000
            else:
                self._impacto = True
        elif acao is Acao.VIRAR_ESQUERDA:
            self.direcao = self.direcao.esquerda()
        elif acao is Acao.VIRAR_DIREITA:
            self.direcao = self.direcao.direita()
        elif acao is Acao.PEGAR:
            if self.posicao == self.ouro and not self.tem_ouro:
                self.tem_ouro = True
        elif acao is Acao.ATIRAR:
            if self.tem_flecha:
                self.tem_flecha = False
                self.pontuacao -= 10
                x, y = self.posicao
                while 1 <= x <= self.n and 1 <= y <= self.n:
                    if (x, y) == self.wumpus and self.wumpus_vivo:
                        self.wumpus_vivo = False
                        self._grito = True
                        break
                    x, y = x + self.direcao.dx, y + self.direcao.dy
        elif acao is Acao.SAIR:
            if self.posicao == (1, 1):
                self.saiu = True
                self.terminado = True
                if self.tem_ouro:
                    self.pontuacao += 1000
        return self.percepcao()
