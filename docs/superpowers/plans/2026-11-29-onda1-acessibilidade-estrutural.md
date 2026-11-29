# Onda 1 (PR 1B): Acessibilidade Estrutural, Landmarks, aria-live e Alvos de Toque — Plano de Implementação

> **Para trabalhadores agênticos:** SUB-SKILL OBRIGATÓRIA: Use `superpowers:subagent-driven-development` (recomendado) ou `superpowers:executing-plans` para implementar este plano tarefa por tarefa. Os passos usam caixas de seleção (`- [ ]`) para rastreamento.

**Objetivo:** Eliminar os achados estruturais e móveis de acessibilidade WCAG 2.2 AA do protótipo (saltos `h1 → h3`, ausência de `<main>` e *skip-link*, `<footer>` dentro de `<main>`, ausência de retorno `aria-live` no Catálogo, alvos de toque `< 24 px` no celular e ausência de `prefers-reduced-motion`) e travar essas garantias em `_ferramentas/checar.py`.

**Arquitetura:** Alterações em `_ferramentas/checar.py`, geradores (`_ferramentas/gerar_*.py`), folhas de estilo base (`_base/*.css`) e `sobre/index.html`, mantendo o espelho `/canva/` 100% livre de `@media`, `<script>` e links fantasma de skip-link, seguidas de regeneração na ordem canônica.

**Tech Stack:** Python 3.12 (`unittest`, `html.parser`), HTML/CSS estático sem framework, `_ferramentas/checar.py`, GitHub CLI (`gh`).

**Especificação / Diagnóstico:** Matriz comparativa de UX e auditoria WCAG 2.2 em navegador real (`1440×900` e `375×812`) (Issue #30).

## Restrições Globais

- Alterar geradores e CSS-base, nunca apenas os HTMLs gerados.
- Ordem canônica de regeneração: `gerar_produtos.py` → `gerar_manuais.py` → `gerar_institucionais.py` → `gerar_paginas.py` → `gerar_canva.py`.
- Preservar `Big Shoulders Display` nos títulos e não modificar `_ferramentas/gerar_identidade.py` nem `_ferramentas/test_gerar_identidade.py`.
- Espelho `/canva/` (`modo_site=False`): sem `@media`, sem `<script>`, sem `.alfa` e sem `.pular`. Blocos `@media` em `gerar_institucionais.py` devem ser planos para remoção limpa em `gerar_canva.render_institucional()`.
- Política de colaboração v1 (`AGENTS.md`): ramo `dev-1/30-acessibilidade-estrutural`, Conventional Commits em português com `Assisted-by: <ferramenta> (<modelo>)`, zero dados pessoais, e-mail oficial apenas `labescola3d@gmail.com`.

## Foco de Revisão

1. Saltos de nível de título (`h1 → h3`) em `catalogo/index.html` e `manuais/index.html` sem falsos positivos na transição `.tela--pc` → `.tela--cel` → coberto pelo reset de nível por `data-document-role="page"` no `checar.py` e testes em `test_checar.py`.
2. IDs duplicados ou *skip-link* apontando para `<main>` oculto entre telas PC e celular → `#conteudo-pc` e `#conteudo-cel` por tela; `.pular` emitida apenas quando `modo_site=True`.
3. `<footer>` dentro de `<main>` nas institucionais, `sobre/index.html` e espelho `/canva/` (sem confundir com o `<footer>` interno de impressão A4 dos editores) → coberto por `test_landmarks_main_skip_link_e_footer_fora_de_main`.
4. Vazamento de `@media (prefers-reduced-motion: reduce)` para os arquivos `canva/*/index.html` → colocado em `CSS_MODO_SITE` e no bloco `@media` plano de `gerar_institucionais.CSS`, verificado por `test_gerar_canva.py`.
5. Alvos de toque móveis (`<summary>` `20×20 px` e links secundários `15–20 px`) abaixo do mínimo WCAG 2.5.8 AA (`24×24 px`) → ampliados para `44×44 px` no menu e `min-height: 24px` nos links secundários, verificados em `test_checar.py` e no navegador (`375×812`).

---

### Task 1: Hierarquia `h1 → h2 → h3` e contador `aria-live="polite"` no Catálogo e em Manuais

**Arquivos:**
- Modificar: `_ferramentas/test_gerar_paginas.py`
- Modificar: `_ferramentas/test_gerar_manuais.py`
- Modificar: `_ferramentas/gerar_paginas.py`
- Modificar: `_ferramentas/gerar_manuais.py`

**Interfaces:**
- Consome: `CSS` e `FILTRO_JS` em `gerar_paginas.py`; `render_manuais()` em `gerar_manuais.py`.
- Produz: `<h2 class="sr-only">` antes das grades e `<p class="contagem" role="status" aria-live="polite">` atualizado dinamicamente em `FILTRO_JS`.

- [ ] **Step 1:** Adicionar testes que falham em `test_gerar_paginas.py` (`TestCatalogo`) e `test_gerar_manuais.py` (`TestManuais`).
- [ ] **Step 2:** Rodar `test_gerar_paginas.py` e `test_gerar_manuais.py` e confirmar FAIL.
- [ ] **Step 3:** Inserir `<h2 class="sr-only">`, `.contagem` e atualização no `FILTRO_JS` em `gerar_paginas.py` e `gerar_manuais.py`.
- [ ] **Step 4:** Rodar os dois testes e confirmar PASS.
- [ ] **Step 5:** Commitar apenas os arquivos `.py`.

---

### Task 2: Guardrails em `_ferramentas/checar.py`

**Arquivos:**
- Modificar: `_ferramentas/test_checar.py`
- Modificar: `_ferramentas/checar.py`

**Interfaces:**
- Consome: `_Leitor` (`HTMLParser`) em `checar.py`.
- Produz: detecção de salto de título (`h{n} -> h{m}`, reiniciando por `data-document-role="page"`) e proibição de `outline: none`/`0` em `<style>`.

- [ ] **Step 1:** Adicionar `test_salto_de_nivel_de_titulo_falha` e `test_outline_none_no_style_falha` em `test_checar.py`.
- [ ] **Step 2:** Rodar `test_checar.py` e confirmar FAIL.
- [ ] **Step 3:** Implementar `ultimo_h` e `em_style` em `_Leitor` (`checar.py`).
- [ ] **Step 4:** Rodar `test_checar.py` e confirmar PASS.
- [ ] **Step 5:** Commitar `_ferramentas/test_checar.py` e `_ferramentas/checar.py`.

---

### Task 3: `<main>`, *skip-link* `.pular` e `<footer>` fora de `<main>`

**Arquivos:**
- Modificar: `_ferramentas/test_checar.py`
- Modificar: `_ferramentas/gerar_paginas.py`
- Modificar: `_ferramentas/gerar_produtos.py`
- Modificar: `_ferramentas/gerar_manuais.py`
- Modificar: `_ferramentas/gerar_institucionais.py`
- Modificar: `_ferramentas/gerar_canva.py`
- Modificar: `sobre/index.html`

**Interfaces:**
- Consome: `render_home()`, `render_catalogo()`, `gerar_produtos.pagina()`, `render_manuais()`, `gerar_institucionais.pagina()`, `gerar_canva.render_institucional()`.
- Produz: `<a class="pular" ...>` (quando `modo_site=True`), `<main id="conteudo-..." tabindex="-1">` e `<footer>` fora de `<main>`.

- [ ] **Step 1:** Adicionar `test_landmarks_main_skip_link_e_footer_fora_de_main` em `test_checar.py`.
- [ ] **Step 2:** Rodar `test_checar.py` e confirmar FAIL.
- [ ] **Step 3:** Atualizar os 5 geradores Python e `sobre/index.html`.
- [ ] **Step 4:** Rodar `test_checar.py` e confirmar PASS.
- [ ] **Step 5:** Commitar os 7 arquivos.

---

### Task 4: Alvos de toque (WCAG 2.5.8 AA), `.sr-only`/`.pular`, `:focus-visible` e `prefers-reduced-motion`

**Arquivos:**
- Modificar: `_ferramentas/test_checar.py`
- Modificar: `_base/site.css`
- Modificar: `_base/produto.css`
- Modificar: `_ferramentas/gerar_produtos.py` (`CSS_MODO_SITE`, `CSS_MENU_CEL`)
- Modificar: `_ferramentas/gerar_institucionais.py` (`CSS`)
- Modificar: `sobre/index.html`

- [ ] **Step 1:** Adicionar `test_alvos_de_toque_foco_e_reduced_motion` em `test_checar.py`.
- [ ] **Step 2:** Rodar `test_checar.py` e confirmar FAIL.
- [ ] **Step 3:** Atualizar `_base/site.css`, `_base/produto.css`, `gerar_produtos.py`, `gerar_institucionais.py` e `sobre/index.html`.
- [ ] **Step 4:** Rodar `test_checar.py` e confirmar PASS.
- [ ] **Step 5:** Commitar os 6 arquivos.

---

### Task 5: Regeneração canônica, verificação completa, navegador, revisão e merge

- [ ] **Step 1:** Regenerar todas as páginas (`gerar_produtos.py` → `gerar_manuais.py` → `gerar_institucionais.py` → `gerar_paginas.py` → `gerar_canva.py`).
- [ ] **Step 2:** Rodar `py -I -X utf8 -m unittest discover -s _ferramentas` e `py -I -X utf8 _ferramentas/checar.py $(git ls-files '*.html')`.
- [ ] **Step 3:** Commitar HTMLs regenerados e validar `git diff -- '*.html'` vazio após `unittest`.
- [ ] **Step 4:** Conferir no navegador (`1440×900` e `375×812`) + revisão independente da branch `dev-1/30-acessibilidade-estrutural` + eventual passada única de correção.
- [ ] **Step 5:** Enviar ramo, abrir PR (`Fecha #30`), aguardar CI `testes`, executar *squash merge* na `main` e fechar Issue #30.
