# Plano: Onda 2 · PR 2A — Lupa funcional, filtros compactos e redes no rodapé

> Referência: Issue #34 (relacionada a #7) · Ramo `dev-1/34-onda2-busca-filtros-redes`

## Objetivo

Melhorar a descoberta de materiais e a coerência de navegação do protótipo sem depender de telas em obras ou atalhos quebrados: ligar a lupa do menu à busca real do Catálogo, compactar filtros secundários na 1ª dobra desktop e ativar os links oficiais das redes sociais no rodapé.

## Tarefas

### Tarefa 1 — Lupa ligada à busca do Catálogo (TDD)
- **RED:** adicionar `test_lupa_leva_a_busca_no_desktop_mobile_e_institucionais` em `_ferramentas/test_checar.py` cobrindo Home, Catálogo, Produto, Manuais, Licença e `sobre/index.html`, além de `.lupa` 44×44 px em `_base/site.css` e foco automático de `buscar=1` em `FILTRO_JS`.
- **GREEN:**
  - `_ferramentas/gerar_produtos.py`: atualizar `menu()` (desktop + `<div class="acoes-cel">` no celular com lupa e menu), `cabecalho_simples()` e `CSS_MENU_CEL`.
  - `_base/site.css`: adicionar `.menu .lupa` com alvo mínimo de `44×44 px`.
  - `sobre/index.html`: acrescentar o mesmo link de lupa no `<header class="cab">`.
  - `_ferramentas/gerar_paginas.py`: adicionar `id="busca-{tela}"` em `_filtros()` e suporte a `?buscar=1` + hash `#busca-pc`/`#busca-cel` em `FILTRO_JS`.
- **Commit:** `feat(navegacao): liga lupa a busca do catalogo no desktop, mobile e institucionais`.

### Tarefa 2 — Compactar filtros na dobra desktop do Catálogo (TDD)
- **RED:** adicionar `test_catalogo_compacta_filtros_secundarios_no_desktop_e_mantem_canva_aberto` em `_ferramentas/test_gerar_paginas.py`.
- **GREEN:** extrair `_grupo_filtro()` e atualizar `_filtros()` e `CSS` em `_ferramentas/gerar_paginas.py` mantendo busca + `Tipo` na 1ª dobra e os demais grupos em `<details class="filtrar-mais">` (aberto no espelho `/canva/` quando `modo_site=False`).
- **Commit:** `feat(catalogo): compacta filtros secundarios na dobra desktop mantendo tipo e busca visiveis`.

### Tarefa 3 — Links oficiais das redes sociais no rodapé (TDD)
- **RED:** adicionar `test_rodape_tem_links_oficiais_das_redes_com_alvo_44px` em `_ferramentas/test_checar.py`.
- **GREEN:**
  - `_ferramentas/gerar_produtos.py`: definir `REDES_SOCIAIS` + `rodape(raiz)` com links oficiais `target="_blank" rel="noopener noreferrer"` e usar em `_tela`.
  - `_ferramentas/gerar_paginas.py`: delegar `_rodape(raiz)` para `rodape(raiz)`.
  - `_base/site.css`: definir `.redes a` com área clicável mínima de `44×44 px`.
- **Commit:** `feat(rodape): ativa links oficiais das redes sociais e unifica rodape nos geradores`.

### Tarefa 4 — Regeneração, verificação, revisão e PR
- Rodar `gerar_produtos.py` → `gerar_manuais.py` → `gerar_institucionais.py` → `gerar_paginas.py` → `gerar_canva.py`.
- Commitar HTMLs gerados e rodar `unittest discover -s _ferramentas`, `checar.py` em todos os HTMLs e `git diff --exit-code -- '*.html'`.
- Revisar ramo completo por subagente somente leitura, limpar `.superpowers/sdd/`, enviar ramo `dev-1/34-onda2-busca-filtros-redes` e abrir PR com `Fecha #34` + `Relacionado a #7`.
