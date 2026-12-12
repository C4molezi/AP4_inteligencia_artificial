"""Algoritmos de inferencia: KB |= consulta ?

Neste arquivo VOCE implementa:
  * tt_entails            (Etapa 1) -- verificacao de modelos por tabela-verdade
  * sentencas_relevantes  (Etapa 2) -- filtro de sentencas relevantes

O motor dpll_entails ja e fornecido. Voces NAO precisam entende-lo agora:
ele se baseia em satisfatibilidade (algoritmo DPLL), assunto das proximas
aulas. Neste trabalho ele e uma "caixa-preta" que da as mesmas respostas
que o TT-Entails, so que muito mais rapido, e serve para conferir o seu
tt_entails.
"""

from __future__ import annotations

from .logica import Nao, Sentenca, para_fnc


# ======================================================================
# Etapa 1: verificacao de modelos (TT-Entails)
# ======================================================================
def tt_entails(sentencas: list, consulta: Sentenca) -> bool:
    """Retorna True se e somente se a conjuncao das `sentencas` implica
    logicamente a `consulta` (KB |= consulta), enumerando TODOS os modelos
    possiveis para os simbolos que aparecem nas sentencas e na consulta.

    Lembre: KB |= a  se e so se  em todo modelo em que todas as sentencas da
    KB sao verdadeiras, a tambem e verdadeira.

    Dicas:
      * s.simbolos() devolve os nomes dos simbolos de s;
      * s.avaliar(modelo) avalia s num modelo (dict nome -> bool);
      * a versao recursiva do livro (AIMA, Fig. 7.10) e a mais simples:
        atribua True/False ao primeiro simbolo ainda livre e recorra.
    """
    simbolos = set()

    for sentenca in sentencas:
        simbolos.update(sentenca.simbolos())

    simbolos.update(consulta.simbolos())

    def verificar_modelos(simbolos_restantes, modelo):
        if not simbolos_restantes:
            kb_verdadeira=all(
                sentenca.avaliar(modelo)
                for sentenca in sentencas
                )
            return not kb_verdadeira or consulta.avaliar(modelo)

        simbolo = simbolos_restantes[0]
        restantes = simbolos_restantes[1:]

        modelo_verdadeiro = modelo.copy()
        modelo_verdadeiro[simbolo] = True

        modelo_falso = modelo.copy()
        modelo_falso[simbolo] = False

        return(
            verificar_modelos(restantes, modelo_verdadeiro)
            and
            verificar_modelos(restantes, modelo_falso)
        )

    return verificar_modelos(sorted(simbolos), {})
# ======================================================================
# Etapa 2: filtro de sentencas relevantes
# ======================================================================
def sentencas_relevantes(sentencas: list, consulta: Sentenca) -> list:
    """Retorna a sublista de `sentencas` que pode influenciar a consulta.

    Uma sentenca e relevante se compartilha algum simbolo com a consulta,
    OU compartilha algum simbolo com outra sentenca relevante (fecho
    transitivo). Sentencas que nao se "conectam" a consulta por nenhuma
    cadeia de simbolos compartilhados podem ser descartadas.

    (Isto e correto quando a KB e consistente -- o que vale aqui, pois ela
    descreve um mundo real.)

    Mantenha a ordem original das sentencas no resultado.
    """
    # Fecho transitivo: comeca com os simbolos da consulta e, a cada rodada,
    # absorve toda sentenca que toca algum simbolo ja alcancado (e passa a
    # alcancar tambem os simbolos dela). Para quando uma rodada nao muda nada.
    alcancados = set(consulta.simbolos())
    simbolos_de = [s.simbolos() for s in sentencas]
    relevante = [False] * len(sentencas)

    mudou = True
    while mudou:
        mudou = False
        for i, simbs in enumerate(simbolos_de):
            if not relevante[i] and not simbs.isdisjoint(alcancados):
                relevante[i] = True
                alcancados |= simbs
                mudou = True

    # mantem a ordem original
    return [s for s, r in zip(sentencas, relevante) if r]


# ======================================================================
# Fornecido: motor DPLL (caixa-preta -- sera estudado nas proximas aulas)
# ======================================================================
def dpll_satisfazivel(clausulas: list) -> bool:
    """Decide se um conjunto de clausulas (FNC, ver logica.para_fnc) e
    satisfazivel, usando DPLL com propagacao unitaria e literais puros."""
    # converte literais (nome, valor) para inteiros (+i / -i)
    indice = {}
    convertidas = []
    for c in clausulas:
        nova = set()
        for nome, valor in c:
            i = indice.setdefault(nome, len(indice) + 1)
            nova.add(i if valor else -i)
        convertidas.append(frozenset(nova))
    return _dpll(convertidas)


def _simplificar(clausulas, lit):
    novas = []
    for c in clausulas:
        if lit in c:
            continue
        if -lit in c:
            c = c - {-lit}
            if not c:
                return None              # clausula vazia: conflito
        novas.append(c)
    return novas


def _dpll(clausulas) -> bool:
    while True:
        # propagacao unitaria
        unit = next((c for c in clausulas if len(c) == 1), None)
        if unit is not None:
            clausulas = _simplificar(clausulas, next(iter(unit)))
            if clausulas is None:
                return False
            continue
        # literais puros
        literais = set().union(*clausulas) if clausulas else set()
        puros = [l for l in literais if -l not in literais]
        if puros:
            for l in puros:
                clausulas = _simplificar(clausulas, l)
            continue
        break
    if not clausulas:
        return True
    menor = min(clausulas, key=len)
    lit = next(iter(menor))
    for escolha in (lit, -lit):
        resto = _simplificar(clausulas, escolha)
        if resto is not None and _dpll(resto):
            return True
    return False


def dpll_entails(sentencas: list, consulta: Sentenca, cache_fnc: dict = None) -> bool:
    """KB |= consulta  sse  KB & ~consulta e insatisfazivel."""
    clausulas = []
    for s in sentencas:
        if cache_fnc is not None:
            if s not in cache_fnc:
                cache_fnc[s] = para_fnc(s)
            clausulas.extend(cache_fnc[s])
        else:
            clausulas.extend(para_fnc(s))
    clausulas.extend(para_fnc(Nao(consulta)))
    return not dpll_satisfazivel(clausulas)
