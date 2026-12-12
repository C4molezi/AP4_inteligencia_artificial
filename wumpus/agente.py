"""Agente logico para o Mundo de Wumpus.

Neste arquivo VOCE implementa:
  Etapa 2:  planejar_rota, AgenteLogico.casa_segura,
            AgenteLogico.atualizar_seguras, AgenteLogico.escolher_plano
  Etapa 3:  AgenteLogico.localizar_wumpus e o uso da flecha em escolher_plano

REGRA FUNDAMENTAL: toda conclusao sobre perigo (poco ou Wumpus) deve vir de
uma consulta self.kb.ask(...). Nao escreva regras "na mao" do tipo
"se tem brisa, marque os vizinhos como perigosos".

O agente NAO tem acesso ao objeto MundoWumpus; ele so recebe percepcoes.
"""

from __future__ import annotations

from collections import deque

from .ambiente import Acao, Direcao, Percepcao
from .inferencia import dpll_entails
from .kb import BaseConhecimento
from .logica import Nao
from .regras import (P, W, percepcao_para_sentencas, regras_da_casa,
                     regras_iniciais, todas_as_casas, vizinhos)


# ======================================================================
# Fornecido: utilitarios de movimentacao
# ======================================================================
def direcao_entre(origem, destino) -> Direcao:
    """Direcao para ir de `origem` a uma casa ADJACENTE `destino`."""
    dx, dy = destino[0] - origem[0], destino[1] - origem[1]
    for d in Direcao:
        if (d.dx, d.dy) == (dx, dy):
            return d
    raise ValueError(f"{origem} e {destino} nao sao adjacentes.")


def acoes_para_virar(atual: Direcao, alvo: Direcao) -> list:
    """Menor sequencia de giros que leva de `atual` para `alvo`."""
    if atual == alvo:
        return []
    if atual.esquerda() == alvo:
        return [Acao.VIRAR_ESQUERDA]
    if atual.direita() == alvo:
        return [Acao.VIRAR_DIREITA]
    return [Acao.VIRAR_ESQUERDA, Acao.VIRAR_ESQUERDA]


def acoes_para_caminho(caminho: list, direcao: Direcao):
    """Converte um caminho [c0, c1, ..., ck] de casas adjacentes numa lista
    de acoes, partindo de c0 com a `direcao` dada.
    Retorna (acoes, direcao_final)."""
    acoes = []
    for atual, prox in zip(caminho, caminho[1:]):
        alvo = direcao_entre(atual, prox)
        acoes += acoes_para_virar(direcao, alvo)
        acoes.append(Acao.AVANCAR)
        direcao = alvo
    return acoes, direcao


# ======================================================================
# Etapa 2: busca de rotas
# ======================================================================
def planejar_rota(origem, destino, permitidas, n: int):
    """Busca em largura (BFS) de `origem` ate `destino` andando apenas por
    casas em `permitidas` (um conjunto de casas). O proprio `destino` tambem
    precisa estar em `permitidas` (o metodo rota_ate do agente ja cuida
    disso).

    Retorna a lista de casas [origem, ..., destino], ou None se nao houver
    caminho. Se origem == destino, retorna [origem].

    Use vizinhos(x, y, n) para gerar os sucessores.
    """
    if origem not in permitidas or destino not in permitidas:
        return None
    if origem == destino:
        return [origem]

    # BFS: a fronteira e uma fila; `pai` serve de "visitados" e permite
    # reconstruir o caminho ao chegar no destino.
    pai = {origem: None}
    fila = deque([origem])
    while fila:
        atual = fila.popleft()
        for viz in vizinhos(atual[0], atual[1], n):
            if viz in pai or viz not in permitidas:
                continue
            pai[viz] = atual
            if viz == destino:
                caminho = [viz]
                while pai[caminho[-1]] is not None:
                    caminho.append(pai[caminho[-1]])
                return caminho[::-1]
            fila.append(viz)
    return None


# ======================================================================
# O agente
# ======================================================================
class AgenteLogico:
    """Agente baseado em conhecimento (versao simplificada do agente hibrido
    do livro, AIMA 7.7). A posicao e a direcao do agente sao rastreadas
    "procedimentalmente" (fora da KB); a KB guarda o conhecimento sobre
    pocos, Wumpus, brisas e fedores.
    """

    def __init__(self, n: int = 4, metodo: str = "dpll", filtrar: bool = False):
        self.n = n
        self.kb = BaseConhecimento(metodo=metodo, filtrar=filtrar)
        self.kb.tell_varias(regras_iniciais(n))

        self.posicao = (1, 1)
        self.direcao = Direcao.LESTE
        self.tem_ouro = False
        self.tem_flecha = True
        self.wumpus_vivo = True
        self.visitadas = set()
        self.seguras = set()      # casas PROVADAS seguras (inclui as visitadas)
        self.plano = []           # fila de acoes a executar
        self.t = 0

    # ------------------------------------------------------------------
    # Fornecido: ciclo do agente
    # ------------------------------------------------------------------
    def proxima_acao(self, percepcao: Percepcao) -> Acao:
        self.registrar_percepcao(percepcao)
        if not self.plano:
            self.plano = list(self.escolher_plano(percepcao))
            if not self.plano:
                raise RuntimeError("escolher_plano devolveu um plano vazio.")
        acao = self.plano.pop(0)
        self._atualizar_estado(acao)
        return acao

    def registrar_percepcao(self, percepcao: Percepcao) -> None:
        """TELL: acrescenta a KB o que foi percebido na casa atual."""
        x, y = self.posicao
        if percepcao.grito:
            self.wumpus_vivo = False
        if (x, y) not in self.visitadas:
            self.visitadas.add((x, y))
            self.seguras.add((x, y))
            self.kb.tell_varias(regras_da_casa(x, y, self.n))
        self.kb.tell_varias(percepcao_para_sentencas(x, y, percepcao,
                                                     self.wumpus_vivo))

    def _atualizar_estado(self, acao: Acao) -> None:
        self.t += 1
        if acao is Acao.AVANCAR:
            x, y = self.posicao
            nx, ny = x + self.direcao.dx, y + self.direcao.dy
            if 1 <= nx <= self.n and 1 <= ny <= self.n:
                self.posicao = (nx, ny)
        elif acao is Acao.VIRAR_ESQUERDA:
            self.direcao = self.direcao.esquerda()
        elif acao is Acao.VIRAR_DIREITA:
            self.direcao = self.direcao.direita()
        elif acao is Acao.PEGAR:
            self.tem_ouro = True
        elif acao is Acao.ATIRAR:
            self.tem_flecha = False

    def rota_ate(self, destino):
        """Lista de acoes para ir da posicao atual ate `destino`, passando
        apenas por casas seguras (o destino e sempre permitido). Retorna
        None se nao houver rota."""
        permitidas = self.seguras | self.visitadas | {destino}
        caminho = planejar_rota(self.posicao, destino, permitidas, self.n)
        if caminho is None:
            return None
        acoes, _ = acoes_para_caminho(caminho, self.direcao)
        return acoes

    def plano_de_saida(self) -> list:
        """Voltar a (1, 1) por casas seguras e SAIR."""
        return self.rota_ate((1, 1)) + [Acao.SAIR]

    def crenca(self, x: int, y: int) -> str:
        """Usado apenas pela visualizacao."""
        if (x, y) in self.visitadas:
            return "visitada"
        if (x, y) in self.seguras:
            return "segura"
        sentencas = self.kb.sentencas      # consulta direta: nao conta nas estatisticas
        if dpll_entails(sentencas, P(x, y)):
            return "poco"
        if self.wumpus_vivo and dpll_entails(sentencas, W(x, y)):
            return "wumpus"
        return "?"

    # ------------------------------------------------------------------
    # Etapa 2
    # ------------------------------------------------------------------
    def casa_segura(self, x: int, y: int) -> bool:
        """True se a KB PROVA que (x, y) nao tem poco e (se o Wumpus ainda
        estiver vivo) nao tem Wumpus. Use self.kb.ask."""
        # Atencao: "nao ha poco" e Nao(P) provado (ask(Nao(P))), e NAO
        # "not ask(P)": a KB nao saber que ha poco nao e saber que nao ha.
        if not self.kb.ask(Nao(P(x, y))):
            return False
        if self.wumpus_vivo and not self.kb.ask(Nao(W(x, y))):
            return False
        return True

    def atualizar_seguras(self) -> None:
        """Acrescenta a self.seguras as casas ainda nao visitadas que a KB
        prova serem seguras.

        Dica: so vale a pena perguntar pelas casas da FRONTEIRA (nao
        visitadas e vizinhas de alguma visitada). Por que?
        """
        for (x, y) in self._fronteira():
            if (x, y) not in self.seguras and self.casa_segura(x, y):
                self.seguras.add((x, y))

    def _fronteira(self) -> list:
        """Casas nao visitadas vizinhas de alguma casa visitada (ordenadas,
        para o comportamento do agente ser deterministico)."""
        fronteira = set()
        for (x, y) in self.visitadas:
            for v in vizinhos(x, y, self.n):
                if v not in self.visitadas:
                    fronteira.add(v)
        return sorted(fronteira)

    def escolher_plano(self, percepcao: Percepcao) -> list:
        """Chamado quando o plano atual acabou. Devolve uma lista NAO VAZIA
        de acoes. Estrategia sugerida (em ordem de prioridade):

          1. se ha brilho: PEGAR, voltar a (1, 1) e SAIR;
          2. atualizar as casas seguras e ir ate a casa segura NAO VISITADA
             mais proxima (menor numero de acoes);
          3. (Etapa 3) se o Wumpus foi localizado e ainda ha flecha:
             ir ate uma casa visitada vizinha a ele, virar para ele e ATIRAR;
          4. caso contrario: voltar a (1, 1) e SAIR.

        Metodos uteis ja prontos: self.rota_ate(destino),
        self.plano_de_saida(), acoes_para_virar(), direcao_entre().
        """
        # 1. ouro na casa: pegar e sair
        if percepcao.brilho and not self.tem_ouro:
            return [Acao.PEGAR] + self.plano_de_saida()

        # 2. explorar: casa segura nao visitada mais proxima
        self.atualizar_seguras()
        plano = self._plano_de_exploracao()
        if plano:
            return plano

        # 3. (Etapa 3) se o Wumpus foi localizado e ainda ha flecha:
        #    ir ate uma casa visitada vizinha a ele, virar para ele e ATIRAR
        if self.tem_flecha and self.wumpus_vivo:
            pos_wumpus = self.localizar_wumpus()
            if pos_wumpus is not None:
                plano_tiro = self._plano_de_tiro(pos_wumpus)
                if plano_tiro:
                    return plano_tiro

        # 4. nada mais a fazer com seguranca: voltar e sair
        return self.plano_de_saida()

    def _acoes_por_visitadas(self, destino):
        """(acoes, direcao_final) para ir ate `destino` andando somente por
        casas ja visitadas (o destino pode ser nova). None se nao houver."""
        permitidas = self.visitadas | {destino}
        caminho = planejar_rota(self.posicao, destino, permitidas, self.n)
        if caminho is None:
            return None
        return acoes_para_caminho(caminho, self.direcao)

    def _plano_de_exploracao(self):
        """Plano ate a casa segura nao visitada de menor custo (numero de
        acoes, contando os giros), ou None se nao houver nenhuma.

        Andar so por casas visitadas ate a ultima passada garante que o
        agente nunca atravessa uma casa nova sem antes perceber o que ha nela
        (por exemplo, o brilho do ouro)."""
        melhor = None
        for destino in sorted(self.seguras - self.visitadas):
            r = self._acoes_por_visitadas(destino)
            if r is not None and (melhor is None or len(r[0]) < len(melhor)):
                melhor = r[0]
        return melhor

    # ------------------------------------------------------------------
    # Etapa 3
    # ------------------------------------------------------------------
    def localizar_wumpus(self):
        """Retorna a casa (x, y) em que a KB PROVA estar o Wumpus, ou None."""
        for x, y in todas_as_casas(self.n):
            if self.kb.ask(W(x, y)):
                return (x, y)
        return None

    def _plano_de_tiro(self, pos_wumpus):
        """Plano de menor custo para ir ate uma casa visitada vizinha ao
        Wumpus, virar na direcao dele e ATIRAR, ou None se nao houver."""
        melhor = None
        wx, wy = pos_wumpus
        for viz in sorted(vizinhos(wx, wy, self.n)):
            if viz not in self.visitadas:
                continue
            r = self._acoes_por_visitadas(viz)
            if r is None:
                continue
            acoes_rota, dir_final = r
            dir_alvo = direcao_entre(viz, pos_wumpus)
            giros = acoes_para_virar(dir_final, dir_alvo)
            candidato = acoes_rota + giros + [Acao.ATIRAR]
            if melhor is None or len(candidato) < len(melhor):
                melhor = candidato
        return melhor