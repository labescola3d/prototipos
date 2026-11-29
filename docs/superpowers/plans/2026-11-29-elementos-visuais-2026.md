# Plano: Elementos Visuais 2026 no Protótipo

> Referência: Issue #32 · Ramo `dev-1/32-elementos-visuais-2026`

## Objetivo

Integrar os vetores locais de `identidade/elementos/canva-2026/` nas telas do protótipo e no espelho `/canva/`, eliminando a dependência da onda externa (`template.svg`) e preservando acessibilidade (`alt=""`, `aria-hidden="true"`), contagem de capas (`class="capa"`) e publicação estática.

## Tarefas

### Tarefa 1 — Hero com `padrao-icones_roxo.svg` + `mosaico-triangulos.svg`
- **TDD (Red):** adicionar `test_hero_usa_elementos_visuais_locais_sem_template_externo` em `_ferramentas/test_checar.py` verificando ausência de `template.svg` em `_base/site.css` e presença de `mosaico-triangulos.svg`, `padrao-icones_roxo.svg`, `alt=""` e `aria-hidden="true"` em `<div class="onda"` de Home, Catálogo, Produto e Manuais.
- **Implementação (Green):**
  - `_ferramentas/gerar_produtos.py`: criar `onda_hero(raiz: str) -> str` e usar em `_tela`.
  - `_ferramentas/gerar_paginas.py`: importar `onda_hero` e usar em `_topo`.
  - `_base/site.css`: remover `--onda`, estilizar `.onda`, `.padrao-topo`, `.mosaico-topo`, `.tela--cel .mosaico-topo` e `.tela main { position: relative; z-index: 1; }`.
- **Commit:** `feat(identidade): substitui onda externa por mosaico e padrao 2026 no hero`.

### Tarefa 2 — `canto-icone.svg` nos blocos roxos e `linhas-circuito_laranja.svg` na Home
- **TDD (Red):** adicionar `test_canto_nos_blocos_roxos_e_circuito_na_home` em `_ferramentas/test_checar.py` validando `class="decor-canto"` + `canto-icone.svg` + `alt=""` em `_baixar`, `_contato`, `licenca/index.html` e `canva/licenca/index.html` (`src="../../identidade/elementos/canva-2026/canto-icone.svg"`), além de `class="circuito-divisor"` + `linhas-circuito_laranja.svg` + `alt=""` na Home.
- **Implementação (Green):**
  - `_ferramentas/gerar_produtos.py`: criar `_decor_canto(raiz: str) -> str` e inserir em `_baixar` e `_contato`.
  - `_base/produto.css`: adicionar posicionamento relativo ao `.baixar-bloco` e estilos de `.decor-canto`.
  - `_ferramentas/gerar_institucionais.py`: posicionar `.passos` e inserir `decor-canto` em `LICENCA`.
  - `_ferramentas/gerar_canva.py`: ajustar `src="../` para `src="../../` em `_ajustar_caminhos_institucional`.
  - `_ferramentas/gerar_paginas.py`: adicionar `.circuito-divisor` ao `CSS` e inserir `<img class="circuito-divisor" ...>` acima de "Como fazemos" em `render_home`.
- **Commit:** `feat(identidade): aplica canto-icone nos blocos roxos e circuito na home`.

### Tarefa 3 — Regeneração, verificação, revisão e PR
- Rodar em sequência: `gerar_produtos.py` → `gerar_manuais.py` → `gerar_institucionais.py` → `gerar_paginas.py` → `gerar_canva.py`.
- Rodar `py -I -X utf8 -m unittest discover -s _ferramentas` e `py -I -X utf8 _ferramentas/checar.py $(git ls-files '*.html')`.
- Commitar HTMLs gerados (`chore(build): regenera telas e espelho canva apos elementos visuais 2026`) e confirmar `git diff --exit-code -- '*.html'` limpo após nova execução dos testes.
- Revisar ramo completo por subagente somente leitura; corrigir eventuais achados Critical/Important em ciclo TDD único.
- Remover rascunhos temporários em `.superpowers/sdd/`, enviar ramo `dev-1/32-elementos-visuais-2026`, abrir PR com `Fecha #32` e aguardar aprovação para junção.
