"""Base de conhecimento com TELL e ASK.

ARQUIVO FORNECIDO -- NAO MODIFIQUE.
"""

from __future__ import annotations

import time

from .inferencia import dpll_entails, sentencas_relevantes, tt_entails
from .logica import Sentenca

METODOS = ("tt", "dpll")


class BaseConhecimento:
    """Conjunto de sentencas (interpretado como a conjuncao delas).

    metodo:  "tt"   -> usa tt_entails (Etapa 1)
             "dpll" -> usa dpll_entails (fornecido)
    filtrar: se True, aplica sentencas_relevantes (Etapa 2) antes de inferir.
    """

    def __init__(self, metodo: str = "dpll", filtrar: bool = False):
        if metodo not in METODOS:
            raise ValueError(f"metodo deve ser um de {METODOS}")
        self.metodo = metodo
        self.filtrar = filtrar
        self._sentencas = {}             # dict usado como conjunto ordenado
        self._cache_fnc = {}
        # estatisticas (uteis para o relatorio)
        self.num_asks = 0
        self.tempo_asks = 0.0
        self.registro = None             # se for uma lista, cada ASK e registrado

    # ------------------------------------------------------------------
    def tell(self, sentenca: Sentenca) -> None:
        """Acrescenta uma sentenca a KB (duplicatas sao ignoradas)."""
        if not isinstance(sentenca, Sentenca):
            raise TypeError(f"tell espera uma Sentenca, recebeu {sentenca!r}")
        self._sentencas[sentenca] = None

    def tell_varias(self, sentencas) -> None:
        for s in sentencas:
            self.tell(s)

    @property
    def sentencas(self) -> list:
        return list(self._sentencas)

    def __len__(self):
        return len(self._sentencas)

    def __contains__(self, sentenca):
        return sentenca in self._sentencas

    # ------------------------------------------------------------------
    def ask(self, consulta: Sentenca, metodo: str = None) -> bool:
        """Retorna True se a KB implica logicamente a consulta (KB |= consulta).

        Atencao: False NAO significa que a consulta e falsa; significa apenas
        que ela nao pode ser provada com o que a KB sabe.
        """
        metodo = metodo or self.metodo
        sentencas = self.sentencas
        if self.filtrar:
            sentencas = sentencas_relevantes(sentencas, consulta)
        inicio = time.perf_counter()
        if metodo == "tt":
            resposta = tt_entails(sentencas, consulta)
        else:
            resposta = dpll_entails(sentencas, consulta, self._cache_fnc)
        dt = time.perf_counter() - inicio
        self.num_asks += 1
        self.tempo_asks += dt
        if self.registro is not None:
            self.registro.append((tuple(self.sentencas), consulta, resposta))
        return resposta
