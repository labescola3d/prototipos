# Plano: Onda 2 · PR 2B — Home de feira, Sobre o Lab e lupa nos editores

> Referências: Issues #2 e #5 (relacionada a #1) · Ramo `dev-1/2-onda2-home-feira-sobre-lab`

## Objetivo

Executar a segunda entrega da Onda 2: evoluir a Home para o formato *Home de feira* com 3 atalhos diretos ao Catálogo filtrado por URL, publicar `/sobre-o-lab/` com o endereço oficial da UFRJ (Sala G209) e a equipe oficial de `labescola3d.rio.br/equipe/`, e completar a lupa e o link `/sobre-o-lab/` nos dois editores interativos e em `sobre/index.html`.

## Tarefas

### Tarefa 1 — Home de feira com 3 atalhos e filtros por URL (TDD)
- **RED:** adicionar `test_home_de_feira_tem_3_atalhos_e_catalogo_aceita_filtros_por_url` em `_ferramentas/test_gerar_paginas.py`.
- **GREEN:**
  - `_ferramentas/gerar_paginas.py`: adicionar `ATALHOS_HOME`, `_atalhos_home(prefixo_catalogo)`, CSS de `.atalhos` / `.atalho` / `.saiba-mais-acoes`, atualizar `render_home()` (3 atalhos no lugar de `_numeros` e links `sobre-o-lab/` + `licenca/` em "O que é o Lab Escola 3D") e ampliar `FILTRO_JS` para ler `tipo`, `disciplina`, `tempo`, `complexidade` e `etapa` via `URLSearchParams`, abrindo `<details>` ancestral quando aplicável.
- **Commit:** `feat(home): adota home de feira com 3 atalhos e filtros por URL no catalogo`.

### Tarefa 2 — Página oficial `/sobre-o-lab/` + atualização do menu + `/canva/sobre-o-lab/` (TDD)
- **RED:** adicionar `test_sobre_o_lab_tem_endereco_g209_equipe_e_menu_aponta_para_ela` em `_ferramentas/test_checar.py`, incluir `"sobre-o-lab"` em `_ferramentas/test_gerar_canva.py` e trocar `"../em-obras/"` por `"../sobre-o-lab/"` em `_ferramentas/test_gerar_identidade.py`.
- **GREEN:**
  - `_ferramentas/gerar_produtos.py`: atualizar `ITENS_MENU` para apontar `"Sobre o Lab"` para `"sobre-o-lab/"`.
  - `_ferramentas/gerar_institucionais.py`: adicionar `ENDERECO_LAB`, `EQUIPE_LAB` (Gestão, Educacional e Comunicação), `_bloco_equipe()`, `SOBRE_O_LAB`, CSS `.equipe` / `.membro` / `h3` e saída `sobre-o-lab/` em `gerar()`.
  - `_ferramentas/gerar_canva.py`: espelhar `"sobre-o-lab"` em `TELAS_CANVA`, `CSS_CANVA_INST`, `_render_indice()` e `gerar_todos_canva()`.
- **Commit:** `feat(institucional): cria pagina sobre-o-lab com endereco UFRJ e equipe oficial`.

### Tarefa 3 — Atualizar `sobre/index.html` e os 2 editores (`sobre-o-lab/` + lupa `44×44 px`) (TDD)
- **RED:** adicionar `test_editores_e_sobre_tem_lupa_e_link_sobre_o_lab` em `_ferramentas/test_checar.py`.
- **GREEN:** atualizar cabeçalho e tabela de `sobre/index.html` e os cabeçalhos manuais de `catalogo/investigadoras-do-conhecimento/editor/index.html` e `catalogo/expedicao-sonora/editor/index.html`.
- **Commit:** `fix(navegacao): atualiza sobre-o-lab e adiciona lupa nos editores e pagina sobre`.

### Tarefa 4 — Regeneração, verificação, revisão independente e PR
- Rodar `gerar_produtos.py` → `gerar_manuais.py` → `gerar_institucionais.py` → `gerar_paginas.py` → `gerar_identidade.py` → `gerar_canva.py`.
- Commitar HTMLs atualizados + novos (`sobre-o-lab/index.html`, `canva/sobre-o-lab/index.html`).
- Verificar `unittest discover -s _ferramentas`, `checar.py` em todos os `.html` rastreados e `git diff --exit-code -- '*.html'`.
- Revisar ramo completo por subagente `research`, limpar `.superpowers/sdd/`, enviar ramo `dev-1/2-onda2-home-feira-sobre-lab` e abrir PR com `Fecha #2`, `Fecha #5` e `Relacionado a #1`.
