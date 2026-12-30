import unittest

from regras import analisar_links, mascarar_dados


class TestRegras(unittest.TestCase):
    def test_mensagem_comum_nao_gera_alerta(self):
        self.assertEqual(analisar_links("Mãe, chego às 8"), [])

    def test_link_encurtado_sem_https(self):
        self.assertEqual(len(analisar_links("veja http://bit.ly/x")), 2)

    def test_link_com_ip(self):
        self.assertIn("Link usa número de IP em vez de nome",
                      analisar_links("https://192.0.2.1/premio"))

    def test_mascara_dados(self):
        texto = mascarar_dados("CPF 123.456.789-00, fone (49) 99999-0000")
        self.assertEqual(texto, "CPF [CPF], fone [TELEFONE]")


if __name__ == "__main__":
    unittest.main()
