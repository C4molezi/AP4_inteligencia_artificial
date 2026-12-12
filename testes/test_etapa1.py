"""Testes publicos da Etapa 1: representacao e TT-Entails."""
import random
import unittest

from wumpus.inferencia import dpll_entails, tt_entails
from wumpus.logica import E, Implica, Nao, Ou, Simbolo, Sse
from wumpus.regras import (B, P, S, W, percepcao_para_sentencas,
                           regras_da_casa, regras_iniciais, todas_as_casas,
                           vizinhos)
from wumpus.ambiente import Percepcao

A_, B_, C_ = Simbolo("A"), Simbolo("B"), Simbolo("C")


def perc(fedor=False, brisa=False):
    return Percepcao(fedor=fedor, brisa=brisa, brilho=False, impacto=False, grito=False)


class TestVizinhos(unittest.TestCase):
    def test_canto(self):
        self.assertEqual(set(vizinhos(1, 1, 4)), {(2, 1), (1, 2)})
        self.assertEqual(set(vizinhos(4, 4, 4)), {(3, 4), (4, 3)})

    def test_borda_e_meio(self):
        self.assertEqual(set(vizinhos(3, 1, 4)), {(2, 1), (4, 1), (3, 2)})
        self.assertEqual(set(vizinhos(2, 2, 4)), {(1, 2), (3, 2), (2, 1), (2, 3)})

    def test_outro_tamanho(self):
        self.assertEqual(set(vizinhos(3, 3, 3)), {(2, 3), (3, 2)})
        self.assertEqual(len(vizinhos(3, 3, 5)), 4)


class TestRegrasDaCasa(unittest.TestCase):
    # Os testes usam o DPLL fornecido, para nao depender do seu tt_entails.
    def test_brisa_implica_poco_vizinho(self):
        kb = regras_da_casa(1, 1, 4) + [B(1, 1), Nao(P(2, 1))]
        self.assertTrue(dpll_entails(kb, P(1, 2)))

    def test_sem_brisa_implica_vizinhos_sem_poco(self):
        kb = regras_da_casa(2, 2, 4) + [Nao(B(2, 2))]
        for v in [(1, 2), (3, 2), (2, 1), (2, 3)]:
            self.assertTrue(dpll_entails(kb, Nao(P(*v))), v)

    def test_poco_vizinho_implica_brisa(self):
        kb = regras_da_casa(2, 2, 4) + [P(2, 3)]
        self.assertTrue(dpll_entails(kb, B(2, 2)))

    def test_fedor(self):
        kb = regras_da_casa(1, 2, 4) + [S(1, 2), Nao(W(1, 1)), Nao(W(2, 2))]
        self.assertTrue(dpll_entails(kb, W(1, 3)))
        kb = regras_da_casa(1, 2, 4) + [Nao(S(1, 2))]
        self.assertTrue(dpll_entails(kb, Nao(W(1, 3))))

    def test_diagonal_nao_e_vizinha(self):
        simb = set()
        for s in regras_da_casa(2, 2, 4):
            simb |= s.simbolos()
        self.assertNotIn("P_3_3", simb)
        self.assertNotIn("W_1_1", simb)


class TestRegrasIniciais(unittest.TestCase):
    def test_casa_inicial(self):
        kb = regras_iniciais(4)
        self.assertTrue(dpll_entails(kb, Nao(P(1, 1))))
        self.assertTrue(dpll_entails(kb, Nao(W(1, 1))))

    def test_no_maximo_um_wumpus(self):
        kb = regras_iniciais(4) + [W(2, 3)]
        self.assertTrue(dpll_entails(kb, Nao(W(4, 4))))
        self.assertTrue(dpll_entails(kb, Nao(W(3, 2))))

    def test_pelo_menos_um_wumpus(self):
        kb = regras_iniciais(3) + [Nao(W(x, y)) for (x, y) in todas_as_casas(3)
                                   if (x, y) != (3, 2)]
        self.assertTrue(dpll_entails(kb, W(3, 2)))

    def test_nao_sabe_demais(self):
        kb = regras_iniciais(4)
        self.assertFalse(dpll_entails(kb, Nao(W(2, 2))))
        self.assertFalse(dpll_entails(kb, Nao(P(2, 1))))


class TestPercepcao(unittest.TestCase):
    def test_brisa_sem_fedor(self):
        kb = percepcao_para_sentencas(2, 1, perc(brisa=True))
        for q in [B(2, 1), Nao(S(2, 1)), Nao(P(2, 1)), Nao(W(2, 1))]:
            self.assertTrue(dpll_entails(kb, q), q)

    def test_fedor_sem_brisa(self):
        kb = percepcao_para_sentencas(1, 2, perc(fedor=True))
        self.assertTrue(dpll_entails(kb, S(1, 2)))
        self.assertTrue(dpll_entails(kb, Nao(B(1, 2))))

    def test_wumpus_morto(self):
        kb = percepcao_para_sentencas(1, 3, perc(), wumpus_vivo=False)
        self.assertFalse(dpll_entails(kb, Nao(W(1, 3))))
        self.assertTrue(dpll_entails(kb, Nao(P(1, 3))))


class TestTTEntails(unittest.TestCase):
    def test_modus_ponens(self):
        self.assertTrue(tt_entails([A_, Implica(A_, B_)], B_))
        self.assertFalse(tt_entails([A_, Implica(A_, B_)], Nao(B_)))

    def test_disjuncao(self):
        self.assertFalse(tt_entails([Ou(A_, B_)], A_))
        self.assertTrue(tt_entails([Ou(A_, B_), Nao(A_)], B_))

    def test_tautologia_e_kb_vazia(self):
        self.assertTrue(tt_entails([], Ou(A_, Nao(A_))))
        self.assertFalse(tt_entails([], A_))

    def test_kb_inconsistente(self):
        # De uma contradicao, tudo se conclui.
        self.assertTrue(tt_entails([A_, Nao(A_)], C_))

    def test_exemplo_do_livro(self):
        # AIMA, Secao 7.4.3: R1..R5
        kb = [Nao(P(1, 1)),
              Sse(B(1, 1), Ou(P(1, 2), P(2, 1))),
              Sse(B(2, 1), Ou(P(1, 1), P(2, 2), P(3, 1))),
              Nao(B(1, 1)),
              B(2, 1)]
        self.assertTrue(tt_entails(kb, Nao(P(1, 2))))
        self.assertFalse(tt_entails(kb, P(2, 2)))
        self.assertFalse(tt_entails(kb, Nao(P(2, 2))))
        self.assertTrue(tt_entails(kb, Ou(P(2, 2), P(3, 1))))

    def test_concorda_com_dpll(self):
        rng = random.Random(42)
        simb = [Simbolo(c) for c in "ABCDEF"]
        for _ in range(60):
            def lit():
                s = rng.choice(simb)
                return s if rng.random() < 0.5 else Nao(s)
            kb = [Ou(lit(), lit(), lit()) for _ in range(rng.randint(1, 8))]
            q = Ou(lit(), lit()) if rng.random() < 0.5 else lit()
            self.assertEqual(tt_entails(kb, q), dpll_entails(kb, q),
                             f"KB={kb} consulta={q}")


if __name__ == "__main__":
    unittest.main()
