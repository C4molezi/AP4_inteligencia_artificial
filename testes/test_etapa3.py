"""Testes publicos da Etapa 3: localizar e matar o Wumpus."""
import os
import unittest

from wumpus.agente import AgenteLogico
from wumpus.ambiente import MundoWumpus
from wumpus.logica import Nao
from wumpus.regras import S, W, regras_da_casa
from wumpus.simulacao import executar_episodio

MAPAS = os.path.join(os.path.dirname(__file__), "..", "mapas")


class TestEtapa3(unittest.TestCase):
    def test_localizar(self):
        ag = AgenteLogico(4)
        self.assertIsNone(ag.localizar_wumpus())
        ag.kb.tell_varias(regras_da_casa(1, 2, 4))
        ag.kb.tell_varias([S(1, 2), Nao(W(2, 2))])
        self.assertEqual(ag.localizar_wumpus(), (1, 3))

    def test_flecha(self):
        m = MundoWumpus.carregar(os.path.join(MAPAS, "flecha.txt"))
        r = executar_episodio(m, AgenteLogico(4))
        self.assertTrue(r["wumpus_morto"])
        self.assertTrue(r["ouro"])

    def test_grande(self):
        m = MundoWumpus.carregar(os.path.join(MAPAS, "grande5.txt"))
        r = executar_episodio(m, AgenteLogico(5))
        self.assertTrue(r["ouro"])


if __name__ == "__main__":
    unittest.main()
