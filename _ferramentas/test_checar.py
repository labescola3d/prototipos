import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from checar import checar  # noqa: E402

BASE = os.path.join(os.path.dirname(__file__), "..", "_base", "site.css")

BOA = """<!doctype html><html><head>
<style>.x{}</style></head><body>
<section class="tela tela--pc" data-document-role="page" data-label="pc">
  <img src="../_base/icones/lupa.svg" alt="Buscar">
  <a href="../catalogo/">Catálogo</a>
  <a class="botao baixar" href="arquivos/kit.pdf">Baixar</a>
  <a class="card externo" data-autoria="Raiane" href="https://ludopedia.com.br/jogo/x">X</a>
</section>
<section class="tela tela--cel" data-document-role="page" data-label="cel"><h1>Titulo</h1></section>
</body></html>"""


def rodar(html, arquivos=("arquivos/kit.pdf",)):
    pasta = tempfile.mkdtemp()
    for a in arquivos:
        caminho = os.path.join(pasta, a)
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        open(caminho, "wb").close()
    f = os.path.join(pasta, "index.html")
    with open(f, "w", encoding="utf-8") as h:
        h.write(html)
    return " | ".join(checar(f)).lower()


class TestChecar(unittest.TestCase):
    def test_css_local_externo_falha(self):
        self.assertIn("css", rodar(BOA.replace(
            "</head>", '<link rel="stylesheet" href="../_base/site.css"></head>')))

    def test_tela_boa_passa(self):
        self.assertEqual(rodar(BOA), "")

    def test_tela_sem_data_label_falha(self):
        self.assertIn("data-label", rodar(BOA.replace(' data-label="pc"', "")))

    def test_tela_aninhada_falha(self):
        html = BOA.replace("<h1>Titulo</h1>",
                           '<div data-document-role="page" data-label="x"></div>')
        self.assertIn("aninhad", rodar(html))

    def test_fonte_de_icones_falha(self):
        self.assertIn("ícone", rodar(BOA.replace("<h1>", '<i class="fas fa-search"></i><h1>')))
        self.assertIn("ícone", rodar(BOA.replace(
            "</head>", '<link rel="stylesheet" href="https://x/font-awesome/all.css"></head>')))

    def test_link_interno_absoluto_falha(self):
        self.assertIn("relativo", rodar(BOA.replace('href="../catalogo/"', 'href="/catalogo/x/"')))

    def test_link_para_drive_ou_instagram_como_download_falha(self):
        html = BOA.replace('href="arquivos/kit.pdf"', 'href="https://drive.google.com/file/d/1"')
        self.assertIn("drive", rodar(html))
        html = BOA.replace('href="arquivos/kit.pdf"', 'href="https://www.instagram.com/x"')
        self.assertIn("drive", rodar(html))

    def test_email_ou_telefone_no_texto_falha(self):
        self.assertIn("dado pessoal", rodar(BOA.replace("Titulo", "fale com a@b.com")))
        self.assertIn("dado pessoal", rodar(BOA.replace("Titulo", "(21) 99999-0000")))

    def test_img_sem_alt_falha(self):
        self.assertIn("alt", rodar(BOA.replace(' alt="Buscar"', "")))

    def test_botao_baixar_aponta_para_arquivo_existente(self):
        self.assertIn("arquivo", rodar(BOA, arquivos=()))

    def test_tela_celular_tem_largura_fixa_e_quebra_titulo(self):
        css = open(BASE, encoding="utf-8").read()
        self.assertIn(".tela--cel", css)
        self.assertIn("width: 375px", css)
        self.assertIn("overflow-wrap: anywhere", css)

    def test_texto_pequeno_laranja_usa_o_tom_escuro(self):
        site = open(BASE, encoding="utf-8").read()
        prod = open(os.path.join(os.path.dirname(BASE), "produto.css"), encoding="utf-8").read()
        self.assertIn("--laranja-texto: #B34D00", site)
        self.assertRegex(site, r"\.card \.tipo \{[^}]*color: var\(--laranja-texto\)")
        self.assertRegex(prod, r"\.frase \{[^}]*color: var\(--laranja-texto\)")

    def test_botoes_e_selos_respeitam_contraste_aa(self):
        raiz = os.path.dirname(os.path.dirname(BASE))
        with open(os.path.join(raiz, "_base", "produto.css"), encoding="utf-8") as f:
            prod = f.read()
        with open(os.path.join(raiz, "_ferramentas", "gerar_institucionais.py"), encoding="utf-8") as f:
            inst = f.read()
        with open(os.path.join(raiz, "sobre", "index.html"), encoding="utf-8") as f:
            sobre = f.read()
        self.assertRegex(
            prod,
            r"\.baixar-bloco \.botao \{[^}]*background:\s*var\(--laranja-texto\)[^}]*border:\s*2px solid var\(--branco\)",
        )
        self.assertNotIn("background:#E3630D;color:#fff", inst)
        self.assertNotIn("background:#E3630D;color:#fff", sobre)
        self.assertNotIn(".st.alfa{color:#E3630D}", sobre)

    def test_fonte_de_corpo_unificada_em_source_sans_3(self):
        raiz = os.path.dirname(os.path.dirname(BASE))
        with open(os.path.join(raiz, "_base", "site.css"), encoding="utf-8") as f:
            site = f.read()
        with open(os.path.join(raiz, "_ferramentas", "gerar_produtos.py"), encoding="utf-8") as f:
            prod_py = f.read()
        with open(os.path.join(raiz, "_ferramentas", "gerar_canva.py"), encoding="utf-8") as f:
            canva_py = f.read()
        self.assertIn('--titulo: "Big Shoulders Display", sans-serif;', site)
        self.assertIn('--corpo: "Source Sans 3", sans-serif;', site)
        self.assertIn("Source+Sans+3", prod_py)
        self.assertIn("Big+Shoulders+Display", prod_py)
        self.assertNotIn("Roboto", prod_py)
        self.assertNotIn("Roboto", canva_py)

    def test_cabecalho_e_botoes_institucionais_alinhados_ao_site(self):
        from gerar_institucionais import CSS as inst_css
        from gerar_produtos import cabecalho_simples

        cab = cabecalho_simples("../", "Como usar")
        self.assertIn("background:#F2F2F2", cab)
        self.assertIn("border-bottom:1px solid #3026AD", cab)
        self.assertIn("'Source Sans 3'", cab)
        self.assertRegex(inst_css, r"\.botao\{[^}]*background:#3026AD[^}]*letter-spacing:")
        self.assertRegex(inst_css, r"\.selo\{[^}]*border:1px solid #3026AD")
        raiz = os.path.dirname(os.path.dirname(BASE))
        with open(os.path.join(raiz, "sobre", "index.html"), encoding="utf-8") as f:
            sobre = f.read()
        self.assertIn("background:#F2F2F2", sobre)
        self.assertIn("border-bottom:1px solid #3026AD", sobre)
        self.assertRegex(sobre, r"\.selo\{[^}]*border:1px solid #3026AD")
        self.assertRegex(inst_css, r"\.botao\{[^}]*border:1px solid #3026AD")
        for ed in (
            os.path.join(raiz, "catalogo", "expedicao-sonora", "editor", "index.html"),
            os.path.join(raiz, "catalogo", "investigadoras-do-conhecimento", "editor", "index.html"),
        ):
            with open(ed, encoding="utf-8") as f:
                ed_html = f.read()
            self.assertIn("background:#F2F2F2", ed_html, ed)
            self.assertIn("border-bottom:1px solid #3026AD", ed_html, ed)
            self.assertIn("#B34D00", ed_html, ed)

    def test_salto_de_nivel_de_titulo_falha(self):
        self.assertIn("salto", rodar(BOA.replace("<h1>Titulo</h1>", "<h1>A</h1><h3>B</h3>")))
        self.assertEqual(rodar(BOA.replace("<h1>Titulo</h1>", "<h1>A</h1><h2>B</h2><h3>C</h3>")), "")
        dupla = BOA.replace("</section>", "<h1>PC</h1><h2>Meio</h2><h3>Fim</h3></section>", 1)
        self.assertEqual(rodar(dupla), "")

    def test_outline_none_no_style_falha(self):
        self.assertIn("outline", rodar(BOA.replace("<style>.x{}</style>", "<style>a:focus{outline:none}</style>")))
        self.assertIn("outline", rodar(BOA.replace("<style>.x{}</style>", "<style>input{outline: 0;}</style>")))
        self.assertEqual(rodar(BOA.replace("<style>.x{}</style>", "<style>a:focus-visible{outline:3px solid #B34D00}</style>")), "")

    def test_landmarks_main_skip_link_e_footer_fora_de_main(self):
        from gerar_canva import render_institucional
        from gerar_institucionais import pagina as inst_pagina
        from gerar_manuais import render_manuais
        from gerar_paginas import render_catalogo, render_home
        from gerar_produtos import PRODUTOS, pagina as prod_pagina

        for html_site in (render_home(), render_catalogo(), prod_pagina(PRODUTOS[0]), render_manuais()):
            self.assertIn('<a class="pular" href="#conteudo-pc">', html_site)
            self.assertIn('<main id="conteudo-pc" tabindex="-1">', html_site)
            self.assertIn('<a class="pular" href="#conteudo-cel">', html_site)
            self.assertIn('<main id="conteudo-cel" tabindex="-1">', html_site)
            self.assertLess(html_site.index("</main>"), html_site.index("<footer"))

        for html_canva in (
            render_home(modo_site=False),
            render_catalogo(modo_site=False),
            prod_pagina(PRODUTOS[0], modo_site=False),
            render_manuais(modo_site=False),
            render_institucional("T", "<p>X</p>", "", "licenca"),
        ):
            self.assertNotIn('class="pular"', html_canva)
            self.assertIn("<main", html_canva)

        inst = inst_pagina("T", "<p>X</p>")
        raiz = os.path.dirname(os.path.dirname(BASE))
        with open(os.path.join(raiz, "sobre", "index.html"), encoding="utf-8") as f:
            sobre = f.read()
        for doc in (inst, sobre):
            self.assertIn('<a class="pular" href="#conteudo">', doc)
            self.assertIn('<main id="conteudo" tabindex="-1">', doc)
            self.assertLess(doc.index("</main>"), doc.index("<footer"))

        inst_canva = render_institucional("T", "<p>X</p>", "", "licenca")
        self.assertLess(inst_canva.index("</main>"), inst_canva.index("<footer"))

    def test_alvos_de_toque_foco_e_reduced_motion(self):
        from gerar_canva import render_institucional
        from gerar_institucionais import CSS as inst_css
        from gerar_produtos import CSS_MENU_CEL, CSS_MODO_SITE

        raiz = os.path.dirname(os.path.dirname(BASE))
        with open(os.path.join(raiz, "_base", "site.css"), encoding="utf-8") as f:
            site = f.read()
        with open(os.path.join(raiz, "_base", "produto.css"), encoding="utf-8") as f:
            prod = f.read()
        with open(os.path.join(raiz, "sobre", "index.html"), encoding="utf-8") as f:
            sobre = f.read()

        self.assertIn("min-width: 44px; min-height: 44px", CSS_MENU_CEL)
        self.assertIn("prefers-reduced-motion: reduce", CSS_MODO_SITE)
        self.assertIn("prefers-reduced-motion:reduce", inst_css)
        self.assertIn("prefers-reduced-motion:reduce", sobre)
        self.assertIn(".sr-only", site)
        self.assertIn(".pular:focus", site)
        for css_txt in (site, prod, inst_css, sobre):
            self.assertIn(":focus-visible", css_txt)
            self.assertRegex(css_txt, r"min-height:\s*24px")
        self.assertIn(".passos a:focus-visible{outline:3px solid #fff;outline-offset:2px}", inst_css)
        self.assertNotIn("@media", render_institucional("T", "<p>X</p>", "", "licenca"))

    def test_card_externo_tem_credito_e_destino(self):
        self.assertIn("externo", rodar(BOA.replace(' data-autoria="Raiane"', "")))
        self.assertIn("externo", rodar(BOA.replace('href="https://ludopedia.com.br/jogo/x"', 'href="x/"')))

    def test_iframe_sem_title_reprova(self):
        self.assertIn("iframe", rodar(BOA.replace("</section>", '<iframe src="https://www.printables.com/embed/1"></iframe></section>', 1)))

    def test_capa_acima_de_80kb_reprova(self):
        pasta = tempfile.mkdtemp()
        os.makedirs(os.path.join(pasta, "capas"))
        with open(os.path.join(pasta, "capas", "x.jpg"), "wb") as h:
            h.write(b"0" * (81 * 1024))
        f = os.path.join(pasta, "index.html")
        with open(f, "w", encoding="utf-8") as h:
            h.write('<section data-document-role="page" data-label="a"><img class="capa" src="capas/x.jpg" alt="x"></section>')
        self.assertIn("capa pesada", " | ".join(checar(f)))

    def test_capa_sem_arquivo_reprova(self):
        pasta = tempfile.mkdtemp()
        f = os.path.join(pasta, "index.html")
        with open(f, "w", encoding="utf-8") as h:
            h.write('<section data-document-role="page" data-label="a"><img class="capa" src="capas/nao.jpg" alt="x"></section>')
        self.assertIn("capa sem arquivo", " | ".join(checar(f)))

    def test_capa_leve_passa(self):
        pasta = tempfile.mkdtemp()
        os.makedirs(os.path.join(pasta, "capas"))
        with open(os.path.join(pasta, "capas", "x.jpg"), "wb") as h:
            h.write(b"0" * (40 * 1024))
        f = os.path.join(pasta, "index.html")
        with open(f, "w", encoding="utf-8") as h:
            h.write('<section data-document-role="page" data-label="a"><img class="capa" src="capas/x.jpg" alt="x"></section>')
        self.assertEqual(checar(f), [])

    def test_hero_usa_elementos_visuais_locais_sem_template_externo(self):
        import re
        from gerar_manuais import render_manuais
        from gerar_paginas import render_catalogo, render_home
        from gerar_produtos import PRODUTOS, pagina as prod_pagina

        with open(BASE, encoding="utf-8") as f:
            site_css = f.read()
        self.assertNotIn("template.svg", site_css)

        for nome, html in (
            ("home", render_home()),
            ("catalogo", render_catalogo()),
            ("produto", prod_pagina(PRODUTOS[0])),
            ("manuais", render_manuais()),
        ):
            blocos = re.findall(r'<div class="onda"[^>]*>.*?</div>', html, flags=re.S)
            self.assertEqual(len(blocos), 2, f"{nome}: esperado 2 blocos .onda (pc e cel)")
            for bloco in blocos:
                self.assertIn("padrao-icones_roxo.svg", bloco, nome)
                self.assertIn("mosaico-triangulos.svg", bloco, nome)
                self.assertIn('alt=""', bloco, nome)
                self.assertIn('aria-hidden="true"', bloco, nome)
                self.assertNotIn('class="capa"', bloco, nome)

    def test_canto_nos_blocos_roxos_e_circuito_na_home(self):
        import re
        from gerar_canva import render_institucional
        from gerar_institucionais import LICENCA, pagina as inst_pagina
        from gerar_paginas import render_home
        from gerar_produtos import PRODUTOS, pagina as prod_pagina

        prod_baixar = prod_pagina(PRODUTOS[0])
        prod_contato = prod_pagina(next(p for p in PRODUTOS if "contato" in p))
        licenca_html = inst_pagina("Licença", LICENCA)
        licenca_canva = render_institucional("Licença", LICENCA, "Como usar", "licenca")
        home_html = render_home()

        for nome, doc in (
            ("produto-baixar", prod_baixar),
            ("produto-contato", prod_contato),
            ("licenca", licenca_html),
            ("licenca-canva", licenca_canva),
        ):
            self.assertIn('class="decor-canto"', doc, nome)
            self.assertIn("canto-icone.svg", doc, nome)
            imgs_canto = re.findall(r'<img[^>]*class="decor-canto"[^>]*>', doc)
            self.assertGreaterEqual(len(imgs_canto), 1, nome)
            for tag in imgs_canto:
                self.assertIn('alt=""', tag, nome)
                self.assertIn('aria-hidden="true"', tag, nome)
                self.assertNotIn('class="capa"', tag, nome)

        self.assertIn('src="../../identidade/elementos/canva-2026/canto-icone.svg"', licenca_canva)
        self.assertIn('class="circuito-divisor"', home_html)
        self.assertIn("linhas-circuito_laranja.svg", home_html)
        imgs_circuito = re.findall(r'<img[^>]*class="circuito-divisor"[^>]*>', home_html)
        self.assertEqual(len(imgs_circuito), 2, "home deve ter circuito-divisor em pc e cel")
        for tag in imgs_circuito:
            self.assertIn('alt=""', tag)
            self.assertIn('aria-hidden="true"', tag)
            self.assertNotIn('class="capa"', tag)

    def test_elementos_decorativos_preservam_contraste_wcag_aa(self):
        import re
        from gerar_institucionais import CSS as inst_css

        with open(BASE, encoding="utf-8") as f:
            site = f.read()
        with open(os.path.join(os.path.dirname(BASE), "produto.css"), encoding="utf-8") as f:
            prod = f.read()

        m_padrao = re.search(r"\.padrao-topo\s*\{[^}]*opacity:\s*([0-9.]+)", site)
        self.assertIsNotNone(m_padrao)
        self.assertLessEqual(float(m_padrao.group(1)), 0.025)
        self.assertRegex(site, r"\.tela--cel \.onda\s*\{[^}]*height:\s*60px")

        m_canto_prod = re.search(r"\.decor-canto\s*\{[^}]*opacity:\s*([0-9.]+)", prod)
        m_canto_inst = re.search(r"\.decor-canto\s*\{[^}]*opacity:\s*([0-9.]+)", inst_css)
        self.assertIsNotNone(m_canto_prod)
        self.assertIsNotNone(m_canto_inst)
        self.assertLessEqual(float(m_canto_prod.group(1)), 0.09)
        self.assertLessEqual(float(m_canto_inst.group(1)), 0.09)

    def test_lupa_leva_a_busca_no_desktop_mobile_e_institucionais(self):
        import re
        from gerar_institucionais import LICENCA, pagina as inst_pagina
        from gerar_manuais import render_manuais
        from gerar_paginas import FILTRO_JS, render_catalogo, render_home
        from gerar_produtos import PRODUTOS, pagina as prod_pagina

        with open(BASE, encoding="utf-8") as f:
            site = f.read()
        self.assertRegex(site, r"\.menu\s+\.lupa\s*\{[^}]*min-width:\s*44px;\s*min-height:\s*44px")

        for nome, html_doc, prefixo in (
            ("home", render_home(), ""),
            ("catalogo", render_catalogo(), "../"),
            ("produto", prod_pagina(PRODUTOS[0]), "../../"),
            ("manuais", render_manuais(), "../"),
        ):
            self.assertNotIn("Buscar no catálogo (em obras)", html_doc, nome)
            pc, cel = html_doc.split('<section class="tela tela--cel"', 1)
            self.assertIn(f'<a class="lupa" href="{prefixo}catalogo/?buscar=1#busca-pc">', pc, nome)
            self.assertIn(f'<a class="lupa" href="{prefixo}catalogo/?buscar=1#busca-cel">', cel, nome)
            self.assertIn("lupa.svg", cel, nome)

        raiz = os.path.dirname(os.path.dirname(BASE))
        with open(os.path.join(raiz, "sobre", "index.html"), encoding="utf-8") as f:
            sobre = f.read()
        for nome, doc in (("licenca", inst_pagina("Licença", LICENCA)), ("sobre", sobre)):
            self.assertRegex(doc, r'<a[^>]*class="lupa"[^>]*href="\.\./catalogo/\?buscar=1"', nome)
            self.assertIn("lupa.svg", doc, nome)

        cat = render_catalogo()
        cat_pc, cat_cel = cat.split('<section class="tela tela--cel"', 1)
        self.assertIn('id="busca-pc"', cat_pc)
        self.assertIn('id="busca-cel"', cat_cel)
        self.assertIn("params.get('buscar') === '1'", FILTRO_JS)

    def test_rodape_tem_links_oficiais_das_redes_com_alvo_44px(self):
        import re
        from gerar_manuais import render_manuais
        from gerar_paginas import render_catalogo, render_home
        from gerar_produtos import PRODUTOS, pagina as prod_pagina

        with open(BASE, encoding="utf-8") as f:
            site = f.read()
        self.assertRegex(site, r"\.redes\s+a\s*\{[^}]*min-width:\s*44px;\s*min-height:\s*44px")

        urls = (
            ("instagram.svg", "https://www.instagram.com/labescola3d/"),
            ("facebook.svg", "https://www.facebook.com/labescola3d?locale=pt_BR"),
            ("youtube.svg", "https://www.youtube.com/@labescola3d"),
            ("linkedin.svg", "https://www.linkedin.com/company/labescola3d/posts/?feedView=all"),
        )
        for nome, html_doc in (
            ("home", render_home()),
            ("catalogo", render_catalogo()),
            ("produto", prod_pagina(PRODUTOS[0])),
            ("manuais", render_manuais()),
        ):
            blocos_redes = re.findall(r'<div class="redes">(.*?)</div>', html_doc)
            self.assertEqual(len(blocos_redes), 2, nome)
            for bloco in blocos_redes:
                anchors = re.findall(r'<a href="([^"]+)" target="_blank" rel="noopener noreferrer"><img [^>]+></a>', bloco)
                self.assertEqual(len(anchors), 4, nome)
                for icone, url in urls:
                    self.assertIn(url, anchors, (nome, icone))
                    self.assertIn(f'<a href="{url}" target="_blank" rel="noopener noreferrer"><img src=', bloco, (nome, icone))

    def test_sobre_o_lab_tem_endereco_g209_equipe_e_menu_aponta_para_ela(self):
        from gerar_canva import render_institucional
        from gerar_institucionais import LICENCA, SOBRE_O_LAB, pagina as inst_pagina
        from gerar_manuais import render_manuais
        from gerar_paginas import render_catalogo, render_home
        from gerar_produtos import ITENS_MENU, PRODUTOS, pagina as prod_pagina

        self.assertIn(("Sobre o Lab", "sobre-o-lab/"), ITENS_MENU)
        self.assertNotIn(("Sobre o Lab", "em-obras/"), ITENS_MENU)

        for nome, doc, pref in (
            ("home", render_home(), ""),
            ("catalogo", render_catalogo(), "../"),
            ("produto", prod_pagina(PRODUTOS[0]), "../../"),
            ("manuais", render_manuais(), "../"),
            ("licenca", inst_pagina("Licença", LICENCA), "../"),
        ):
            self.assertIn(f'href="{pref}sobre-o-lab/"', doc, nome)

        sobre_lab = inst_pagina("Sobre o Lab", SOBRE_O_LAB, "Sobre o Lab")
        for trecho in (
            "Sala G209",
            "21941-909",
            "labescola3d@gmail.com",
            "<h3>Gestão</h3>",
            "<h3>Educacional</h3>",
            "<h3>Comunicação</h3>",
            "Carla Cipolla",
            "Raiane Pacheco",
            "Ivan Silveira",
            "Carlos Gonçalves",
            "Eduardo Cóser",
            "Gleyciane Alves Macedo",
            "Lucas Roger",
        ):
            self.assertIn(trecho, sobre_lab)

        canva_sobre = render_institucional("Sobre o Lab", SOBRE_O_LAB, "Sobre o Lab", "sobre-o-lab")
        self.assertIn("Sala G209", canva_sobre)
        self.assertIn("Gestão", canva_sobre)
        self.assertNotIn("@media", canva_sobre)
        self.assertNotIn("<script", canva_sobre)

    def test_editores_e_sobre_tem_lupa_e_link_sobre_o_lab(self):
        raiz = os.path.dirname(os.path.dirname(BASE))
        alvos = (
            (os.path.join(raiz, "sobre", "index.html"), "../"),
            (os.path.join(raiz, "catalogo", "investigadoras-do-conhecimento", "editor", "index.html"), "../../../"),
            (os.path.join(raiz, "catalogo", "expedicao-sonora", "editor", "index.html"), "../../../"),
        )
        for caminho, pref in alvos:
            with open(caminho, encoding="utf-8") as f:
                doc = f.read()
            self.assertIn(f'href="{pref}sobre-o-lab/"', doc, caminho)
            self.assertNotIn(f'href="{pref}em-obras/"', doc, caminho)
            self.assertIn(f'<a class="lupa" href="{pref}catalogo/?buscar=1"', doc, caminho)
            self.assertIn("min-width:44px;min-height:44px", doc, caminho)
            self.assertIn(f'{pref}_base/icones/lupa.svg', doc, caminho)


if __name__ == "__main__":
    unittest.main()
