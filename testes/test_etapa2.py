"""Testes publicos da Etapa 2: filtro, rotas e agente explorador."""
import os
import unittest

from wumpus.agente import AgenteLogico, planejar_rota
from wumpus.ambiente import MundoWumpus, Percepcao
from wumpus.inferencia import sentencas_relevantes
from wumpus.logica import Implica, Nao, Ou, Simbolo
from wumpus.simulacao import executar_episodio

MAPAS = os.path.join(os.path.dirname(__file__), "..", "mapas")
A, B, C, D, X, Y = (Simbolo(c) for c in "ABCDXY")


def perc(fedor=False, brisa=False):
    return Percepcao(fedor=fedor, brisa=brisa, brilho=False, impacto=False, grito=False)


class TestRelevantes(unittest.TestCase):
    def test_cadeia(self):
        s = [Implica(A, B), Ou(X, Y), Implica(B, C), Nao(Y), Implica(C, D)]
        self.assertEqual(sentencas_relevantes(s, A), [Implica(A, B), Implica(B, C), Implica(C, D)])
        self.assertEqual(sentencas_relevantes(s, Y), [Ou(X, Y), Nao(Y)])

    def test_cadeia_fora_de_ordem(self):
        # a ligacao com a consulta aparece depois na lista
        s = [Implica(C, D), Implica(B, C), Implica(A, B)]
        self.assertEqual(sentencas_relevantes(s, A), s)

    def test_nada_relevante(self):
        self.assertEqual(sentencas_relevantes([Ou(X, Y)], A), [])


class TestRota(unittest.TestCase):
    def test_mesma_casa(self):
        self.assertEqual(planejar_rota((1, 1), (1, 1), {(1, 1)}, 4), [(1, 1)])

    def test_caminho_minimo(self):
        perm = {(x, y) for x in range(1, 5) for y in range(1, 5)}
        c = planejar_rota((1, 1), (3, 2), perm, 4)
        self.assertEqual(len(c), 4)
        self.assertEqual(c[0], (1, 1))
        self.assertEqual(c[-1], (3, 2))
        for a, b in zip(c, c[1:]):
            self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)

    def test_respeita_permitidas(self):
        perm = {(1, 1), (1, 2), (1, 3), (2, 3), (3, 3), (3, 2), (3, 1)}
        c = planejar_rota((1, 1), (3, 1), perm, 4)
        self.assertEqual(len(c), 7)
        self.assertTrue(all(x in perm for x in c))

    def test_sem_caminho(self):
        self.assertIsNone(planejar_rota((1, 1), (3, 1), {(1, 1), (3, 1)}, 4))


class TestAgente(unittest.TestCase):
    def test_casa_segura(self):
        ag = AgenteLogico(4)
        ag.registrar_percepcao(perc())
        self.assertTrue(ag.casa_segura(2, 1))
        self.assertTrue(ag.casa_segura(1, 2))
        ag = AgenteLogico(4)
        ag.registrar_percepcao(perc(brisa=True))
        self.assertFalse(ag.casa_segura(2, 1))
        ag = AgenteLogico(4)
        ag.registrar_percepcao(perc(fedor=True))
        self.assertFalse(ag.casa_segura(1, 2))

    def test_atualizar_seguras(self):
        ag = AgenteLogico(4)
        ag.registrar_percepcao(perc())
        ag.atualizar_seguras()
        self.assertTrue({(1, 1), (2, 1), (1, 2)} <= ag.seguras)

    def _rodar(self, nome):
        m = MundoWumpus.carregar(os.path.join(MAPAS, nome))
        return executar_episodio(m, AgenteLogico(m.n))

    def test_facil(self):
        r = self._rodar("facil.txt")
        self.assertTrue(r["ouro"])
        self.assertFalse(r["morreu"])

    def test_aima(self):
        r = self._rodar("aima.txt")
        self.assertTrue(r["ouro"])

    def test_desistir(self):
        r = self._rodar("desistir.txt")
        self.assertFalse(r["morreu"])
        self.assertTrue(r["saiu"])

    def test_nunca_morre(self):
        for semente in range(40):
            m = MundoWumpus.aleatorio(semente=semente)
            r = executar_episodio(m, AgenteLogico(4))
            self.assertFalse(r["morreu"], f"morreu no mapa aleatorio semente={semente}")
            self.assertFalse(r["esgotou"], f"nao terminou: semente={semente}")


if __name__ == "__main__":
    unittest.main()
