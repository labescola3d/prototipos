import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from checar import checar  # noqa: E402
from catalogo import carregar  # noqa: E402
from gerar_paginas import gerar_catalogo, gerar_home, normalizar, numeros  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..")


def ler(arq):
    with open(arq, encoding="utf-8") as f:
        return f.read()


class TestCatalogo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arq = gerar_catalogo(RAIZ)
        cls.html = ler(cls.arq)
        cls.pc = cls.html.split('<section class="tela tela--cel"')[0]

    def test_catalogo_passa_no_validador(self):
        self.assertEqual(checar(self.arq), [])

    def test_catalogo_tem_duas_telas(self):
        self.assertEqual(self.html.count('data-document-role="page"'), 2)

    def test_catalogo_tem_15_cards_por_tela(self):
        self.assertEqual(len(re.findall(r'<(?:a|div) class="card[ "]', self.pc)), 15)

    def test_filtro_jogo_mostra_os_4_jogos(self):
        jogos = set(re.findall(r'data-tipo="jogo"[^>]*>.*?<h3>(.*?)</h3>', self.pc, re.S))
        self.assertEqual(jogos, {"Investigadoras do conhecimento", "Expedição Sonora", "Antropolojogo",
                                 "Através do Espelho"})

    def test_card_externo_leva_a_ludopedia_com_credito(self):
        self.assertIn('data-autoria="Raiane"', self.pc)
        self.assertIn("https://ludopedia.com.br/jogo/atraves-do-espelho", self.pc)

    def test_filtros_tem_os_cinco_grupos(self):
        for g in ("tipo", "disciplina", "tempo", "complexidade", "etapa"):
            self.assertIn(f'data-grupo="{g}"', self.pc, g)

    def test_campo_de_busca(self):
        self.assertIn('<input type="search"', self.pc)
        self.assertIn('aria-label="Buscar no catálogo"', self.pc)

    def test_busca_normalizada(self):
        self.assertEqual(normalizar("Matemática ÇÃO"), "matematica cao")
        m = re.search(r'data-busca="([^"]*)"[^>]*>(?:(?!</a>|</div></div>).)*?<h3>Oficina de Costura</h3>', self.pc, re.S)
        self.assertIsNotNone(m)
        self.assertIn("matematica", m.group(1))
        self.assertIn("costura", m.group(1))

    def test_a_confirmar_fica_fora_do_filtro(self):
        m = re.search(r'<(?:a|div) class="card[^"]*"[^>]*data-slug="expedicao-sonora"[^>]*>', self.pc)
        self.assertIsNotNone(m)
        self.assertIn('data-tempo=""', m.group(0))
        self.assertIn('data-disciplinas="Geografia|Arte"', m.group(0))

    def test_estado_vazio(self):
        self.assertIn("Nenhum material com esses filtros", self.pc)
        self.assertIn("Limpar filtros", self.pc)
        self.assertRegex(self.pc, r'class="vazio"[^>]*hidden')

    def test_pagina_que_ainda_nao_existe_vira_card_sem_link(self):
        from gerar_paginas import card
        base = {c["slug"]: c for c in carregar()}["antropolojogo"]
        h = card(dict(base, slug="nao-existe", href="nao-existe/"))
        self.assertRegex(h, r'^<div class="card em-breve"')
        self.assertNotIn('href="nao-existe/"', h)

    def test_numeros_contados_do_json(self):
        self.assertEqual(numeros(carregar()), [("4 jogos", "para baixar e jogar", "jogo"),
                                               ("4 oficinas", "e formações para professores", "oficina"),
                                               ("3 para o professor", "preparar a aula", "professor"),
                                               ("15 no catálogo", "materiais gratuitos", None)])
        self.assertIn('href="?tipo=jogo"', self.pc)
        self.assertNotIn("15 materiais", self.pc)

    def test_catalogo_aplica_o_filtro_do_endereco(self):
        self.assertIn("URLSearchParams", self.html)

    def test_card_com_imagem_usa_img_e_sem_imagem_reserva(self):
        from gerar_paginas import card
        base = {c["slug"]: c for c in carregar()}["antropolojogo"]
        com = dict(base, imagem={"arquivo": "_base/capas/antropolojogo.jpg", "alt": "Tabuleiro", "origem_canva": "X"})
        h = card(com)
        self.assertIn('<img class="capa" src="../_base/capas/antropolojogo.jpg" alt="Tabuleiro"', h)
        self.assertIn('loading="lazy"', h)
        self.assertNotIn("reservada", h)
        self.assertIn("reservada", card(dict(base, imagem=None)))

    def test_catalogo_sem_salto_de_titulo_e_com_contagem_aria_live(self):
        self.assertIn('<h2 class="sr-only">Materiais disponíveis</h2>', self.pc)
        self.assertLess(self.pc.index('<h2 class="sr-only">Materiais disponíveis</h2>'), self.pc.index('<div class="cards">'))
        self.assertIn('<p class="contagem" role="status" aria-live="polite">Mostrando 15 de 15 resultados</p>', self.pc)
        self.assertIn("contagem.textContent", self.html)

    def test_catalogo_compacta_filtros_secundarios_no_desktop_e_mantem_canva_aberto(self):
        from gerar_paginas import render_catalogo

        self.assertIn('<details class="filtrar-mais">', self.pc)
        self.assertNotIn('<details class="filtrar-mais" open', self.pc)
        idx_filtros = self.pc.index('<div class="filtros">')
        idx_mais = self.pc.index('<details class="filtrar-mais">')
        self.assertLess(idx_filtros, self.pc.index('data-grupo="tipo"'))
        self.assertLess(self.pc.index('data-grupo="tipo"'), idx_mais)
        for g in ("disciplina", "tempo", "complexidade", "etapa"):
            self.assertGreater(self.pc.index(f'data-grupo="{g}"'), idx_mais)

        canva_pc = render_catalogo(modo_site=False).split('<section class="tela tela--cel"')[0]
        self.assertIn('<details class="filtrar-mais" open>', canva_pc)

        regra_summary = re.search(r"\.filtrar summary,\s*\.filtrar-mais summary\s*\{([^}]+)\}", self.pc)
        self.assertIsNotNone(regra_summary)
        self.assertIn("min-height: 44px", regra_summary.group(1))
        self.assertNotIn("inline-flex", regra_summary.group(1))


class TestHome(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arq = gerar_home(RAIZ)
        cls.html = ler(cls.arq)
        cls.pc = cls.html.split('<section class="tela tela--cel"')[0]

    def test_home_passa_no_validador(self):
        self.assertEqual(checar(self.arq), [])

    def test_home_tem_duas_telas(self):
        self.assertEqual(self.html.count('data-document-role="page"'), 2)

    def test_home_leva_ao_catálogo(self):
        self.assertIn('href="catalogo/"', self.pc)
        self.assertIn("Materiais para usar na sua aula", self.pc)

    def test_home_tem_os_4_destaques(self):
        for t in ("Investigadoras do conhecimento", "Expedição Sonora", "Oficina de Gamificação", "Antropolojogo"):
            self.assertIn(t, self.pc)

    def test_home_todos_os_destaques_tem_imagem(self):
        corpo = self.html.split("</style>", 1)[1]
        cel = self.html.split('<section class="tela tela--cel"')[1]
        self.assertEqual(len(re.findall(r'<img class="capa"', self.pc)), 4)
        self.assertEqual(len(re.findall(r'<img class="capa"', cel)), 4)
        self.assertNotIn('class="capa reservada"', corpo)
        self.assertNotIn("Área reservada", corpo)
        self.assertIn(".tela--pc .cards.quatro img.capa { height: 144px; }", self.html)
        for arq in ("investigadoras-do-conhecimento.jpg", "expedicao-sonora.jpg",
                    "oficina-de-gamificacao.jpg", "antropolojogo.jpg"):
            self.assertIn(arq, self.pc, arq)

    def test_faixa_da_home_leva_ao_catalogo_filtrado(self):
        self.assertIn('href="catalogo/?tipo=jogo"', self.pc)
        self.assertIn('href="catalogo/"', self.pc)

    def test_menu_sem_itens_suspensos(self):
        self.assertNotIn("sub-menu", self.html)
        self.assertNotIn("seta-baixo", self.html)

    def test_home_de_feira_tem_3_atalhos_e_catalogo_aceita_filtros_por_url(self):
        from gerar_paginas import FILTRO_JS

        self.assertIn('<div class="atalhos">', self.pc)
        self.assertEqual(self.pc.count('class="atalho"'), 3)
        for href, titulo in (
            ("catalogo/?tipo=jogo", "Vi na visita"),
            ("catalogo/?tempo=ate-50", "Tenho 45 min"),
            ("catalogo/?complexidade=facil", "Sem impressora 3D"),
        ):
            self.assertIn(f'href="{href}"', self.pc)
            self.assertIn(titulo, self.pc)
        self.assertNotIn('<div class="numeros">', self.pc)
        self.assertIn('href="sobre-o-lab/"', self.pc)
        self.assertIn("Saiba mais sobre o Lab", self.pc)
        self.assertIn('href="licenca/"', self.pc)
        self.assertIn("Como usar e adaptar", self.pc)

        for chave in ("tempo", "complexidade", "disciplina", "etapa"):
            self.assertIn(f"'{chave}'", FILTRO_JS)
        self.assertIn("closest('details')", FILTRO_JS)


if __name__ == "__main__":
    unittest.main()
