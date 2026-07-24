import unittest

from game_engine import Medabot, ParteCorpo, executar_acao


class TestBatalha(unittest.TestCase):
    def setUp(self):
        self.jogador = Medabot(
            "Jogador",
            "Teste",
            ParteCorpo("Cabeça", 40, ataque=15, robo_id="teste", slot=1),
            ParteCorpo("Braço", 30, ataque=12, robo_id="teste", slot=2),
            ParteCorpo("Braço", 30, ataque=10, robo_id="teste", slot=3),
            ParteCorpo("Pernas", 50, robo_id="teste", slot=4),
            robo_id="teste",
        )
        self.cpu = Medabot(
            "CPU",
            "Teste",
            ParteCorpo("Cabeça", 40, ataque=14, robo_id="teste", slot=1),
            ParteCorpo("Braço", 30, ataque=11, robo_id="teste", slot=2),
            ParteCorpo("Braço", 30, ataque=10, robo_id="teste", slot=3),
            ParteCorpo("Pernas", 50, robo_id="teste", slot=4),
            robo_id="teste",
        )

    def test_defesa_reduz_dano_e_desativa_escudo(self):
        self.jogador.ativar_defesa()
        resultado = executar_acao(self.cpu, self.jogador, "atacar", escolha=1)

        self.assertEqual(resultado.dano, 7)
        self.assertTrue(any("defendeu" in mensagem.lower() for mensagem in resultado.mensagens))
        self.assertFalse(self.jogador.defesa_ativa)

    def test_concentrar_acumula_energia(self):
        energia = self.jogador.concentrar()

        self.assertEqual(energia, 1)
        self.assertEqual(self.jogador.energia, 1)


if __name__ == "__main__":
    unittest.main()
