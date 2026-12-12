"""Testes do codigo FORNECIDO (logica e DPLL). Devem passar desde o inicio."""
import unittest

from wumpus.inferencia import dpll_entails, dpll_satisfazivel
from wumpus.logica import E, Implica, Nao, Ou, Simbolo, Sse, para_fnc

A, B, C = Simbolo("A"), Simbolo("B"), Simbolo("C")


class TestLogica(unittest.TestCase):
    def test_avaliar(self):
        m = {"A": True, "B": False, "C": True}
        self.assertTrue(Ou(A, B).avaliar(m))
        self.assertFalse(E(A, B).avaliar(m))
        self.assertFalse(Implica(A, B).avaliar(m))
        self.assertTrue(Sse(B, Nao(C)).avaliar(m))
        self.assertTrue((A & ~B).avaliar(m))

    def test_simbolos(self):
        self.assertEqual(Implica(A, Ou(B, Nao(C))).simbolos(), {"A", "B", "C"})

    def test_igualdade(self):
        self.assertEqual(E(A, B), E(A, B))
        self.assertNotEqual(E(A, B), E(B, A))
        self.assertEqual(len({Nao(A), Nao(A)}), 1)

    def test_fnc(self):
        self.assertEqual(para_fnc(Implica(A, B)), [frozenset({("A", False), ("B", True)})])

    def test_dpll(self):
        self.assertTrue(dpll_entails([A, Implica(A, B)], B))
        self.assertFalse(dpll_entails([Ou(A, B)], A))
        self.assertFalse(dpll_satisfazivel(para_fnc(E(A, Nao(A)))))


if __name__ == "__main__":
    unittest.main()
