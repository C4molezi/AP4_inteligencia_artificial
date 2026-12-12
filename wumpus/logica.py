"""Sentencas da logica proposicional.

ARQUIVO FORNECIDO -- NAO MODIFIQUE.

Construcao de sentencas
-----------------------
    A, B = Simbolo("A"), Simbolo("B")
    Nao(A)            ~A
    E(A, B, ...)      (A & B & ...)      -- aceita 1 ou mais argumentos
    Ou(A, B, ...)     (A | B | ...)
    Implica(A, B)     (A => B)
    Sse(A, B)         (A <=> B)

Tambem se pode usar operadores: ~A, A & B, A | B, A >> B (implicacao).

Toda sentenca oferece:
    s.avaliar(modelo)  -> bool   modelo: dict {nome_do_simbolo: bool}
    s.simbolos()       -> frozenset com os NOMES dos simbolos de s

Sentencas sao imutaveis e podem ser usadas em conjuntos e como chaves de
dicionarios. Duas sentencas escritas da mesma forma sao iguais (==).
"""

from __future__ import annotations

from itertools import product


class Sentenca:
    """Classe base. Nao instancie diretamente."""

    def avaliar(self, modelo: dict) -> bool:
        raise NotImplementedError

    def simbolos(self) -> frozenset:
        raise NotImplementedError

    def _chave(self):
        raise NotImplementedError

    def __eq__(self, outro):
        return isinstance(outro, Sentenca) and self._chave() == outro._chave()

    def __hash__(self):
        return hash(self._chave())

    def __repr__(self):
        return str(self)

    # operadores de conveniencia
    def __invert__(self):
        return Nao(self)

    def __and__(self, outro):
        return E(self, outro)

    def __or__(self, outro):
        return Ou(self, outro)

    def __rshift__(self, outro):
        return Implica(self, outro)


class Simbolo(Sentenca):
    def __init__(self, nome: str):
        if not isinstance(nome, str) or not nome:
            raise ValueError("O nome do simbolo deve ser uma string nao vazia.")
        self.nome = nome

    def avaliar(self, modelo):
        try:
            return modelo[self.nome]
        except KeyError:
            raise KeyError(f"O modelo nao atribui valor ao simbolo {self.nome}")

    def simbolos(self):
        return frozenset([self.nome])

    def _chave(self):
        return ("Simbolo", self.nome)

    def __str__(self):
        return self.nome


class Nao(Sentenca):
    def __init__(self, arg: Sentenca):
        _checar(arg)
        self.arg = arg

    def avaliar(self, modelo):
        return not self.arg.avaliar(modelo)

    def simbolos(self):
        return self.arg.simbolos()

    def _chave(self):
        return ("Nao", self.arg._chave())

    def __str__(self):
        return f"~{self.arg}"


class _Nario(Sentenca):
    _op = "?"

    def __init__(self, *args: Sentenca):
        if len(args) == 1 and isinstance(args[0], (list, tuple, set, frozenset)):
            args = tuple(args[0])     # permite E([a, b, c])
        if not args:
            raise ValueError(f"{type(self).__name__} precisa de ao menos 1 argumento.")
        for a in args:
            _checar(a)
        self.args = tuple(args)

    def simbolos(self):
        return frozenset().union(*(a.simbolos() for a in self.args))

    def _chave(self):
        return (type(self).__name__, tuple(a._chave() for a in self.args))

    def __str__(self):
        if len(self.args) == 1:
            return str(self.args[0])
        return "(" + f" {self._op} ".join(str(a) for a in self.args) + ")"


class E(_Nario):
    _op = "&"

    def avaliar(self, modelo):
        return all(a.avaliar(modelo) for a in self.args)


class Ou(_Nario):
    _op = "|"

    def avaliar(self, modelo):
        return any(a.avaliar(modelo) for a in self.args)


class Implica(Sentenca):
    def __init__(self, antecedente: Sentenca, consequente: Sentenca):
        _checar(antecedente)
        _checar(consequente)
        self.antecedente, self.consequente = antecedente, consequente

    def avaliar(self, modelo):
        return (not self.antecedente.avaliar(modelo)) or self.consequente.avaliar(modelo)

    def simbolos(self):
        return self.antecedente.simbolos() | self.consequente.simbolos()

    def _chave(self):
        return ("Implica", self.antecedente._chave(), self.consequente._chave())

    def __str__(self):
        return f"({self.antecedente} => {self.consequente})"


class Sse(Sentenca):
    def __init__(self, esquerda: Sentenca, direita: Sentenca):
        _checar(esquerda)
        _checar(direita)
        self.esquerda, self.direita = esquerda, direita

    def avaliar(self, modelo):
        return self.esquerda.avaliar(modelo) == self.direita.avaliar(modelo)

    def simbolos(self):
        return self.esquerda.simbolos() | self.direita.simbolos()

    def _chave(self):
        return ("Sse", self.esquerda._chave(), self.direita._chave())

    def __str__(self):
        return f"({self.esquerda} <=> {self.direita})"


def _checar(s):
    if not isinstance(s, Sentenca):
        raise TypeError(f"Esperava uma Sentenca, recebi {s!r} ({type(s).__name__}).")


# ----------------------------------------------------------------------
# Forma normal conjuntiva (usada pelo DPLL)
# ----------------------------------------------------------------------
# Um literal e um par (nome, valor): ("P_1_2", True) representa P_1_2 e
# ("P_1_2", False) representa ~P_1_2. Uma clausula e um frozenset de
# literais (disjuncao). Uma FNC e uma lista de clausulas (conjuncao).

def _eliminar_implicacoes(s: Sentenca) -> Sentenca:
    if isinstance(s, Simbolo):
        return s
    if isinstance(s, Nao):
        return Nao(_eliminar_implicacoes(s.arg))
    if isinstance(s, E):
        return E(*(_eliminar_implicacoes(a) for a in s.args))
    if isinstance(s, Ou):
        return Ou(*(_eliminar_implicacoes(a) for a in s.args))
    if isinstance(s, Implica):
        a = _eliminar_implicacoes(s.antecedente)
        b = _eliminar_implicacoes(s.consequente)
        return Ou(Nao(a), b)
    if isinstance(s, Sse):
        a = _eliminar_implicacoes(s.esquerda)
        b = _eliminar_implicacoes(s.direita)
        return E(Ou(Nao(a), b), Ou(Nao(b), a))
    raise TypeError(s)


def _empurrar_negacao(s: Sentenca, negar: bool = False) -> Sentenca:
    if isinstance(s, Simbolo):
        return Nao(s) if negar else s
    if isinstance(s, Nao):
        return _empurrar_negacao(s.arg, not negar)
    if isinstance(s, E):
        filhos = [_empurrar_negacao(a, negar) for a in s.args]
        return Ou(*filhos) if negar else E(*filhos)
    if isinstance(s, Ou):
        filhos = [_empurrar_negacao(a, negar) for a in s.args]
        return E(*filhos) if negar else Ou(*filhos)
    raise TypeError(s)


def _fnc_nnf(s: Sentenca) -> list:
    if isinstance(s, Simbolo):
        return [frozenset([(s.nome, True)])]
    if isinstance(s, Nao):               # em NNF, so nega simbolos
        return [frozenset([(s.arg.nome, False)])]
    if isinstance(s, E):
        clausulas = []
        for a in s.args:
            clausulas.extend(_fnc_nnf(a))
        return clausulas
    if isinstance(s, Ou):
        partes = [_fnc_nnf(a) for a in s.args]
        clausulas = []
        for combinacao in product(*partes):
            c = frozenset().union(*combinacao)
            if not any((nome, not v) in c for nome, v in c):   # descarta tautologias
                clausulas.append(c)
        return clausulas
    raise TypeError(s)


def para_fnc(s: Sentenca) -> list:
    """Converte uma sentenca para FNC: lista de clausulas (frozensets de
    literais). Exemplo: para_fnc(A >> B) == [frozenset({('A', False), ('B', True)})]"""
    _checar(s)
    clausulas = _fnc_nnf(_empurrar_negacao(_eliminar_implicacoes(s)))
    vistas, resultado = set(), []
    for c in clausulas:
        if c not in vistas:
            vistas.add(c)
            resultado.append(c)
    return resultado
