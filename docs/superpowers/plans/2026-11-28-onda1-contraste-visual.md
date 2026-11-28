# Onda 1 (PR 1A): Contraste WCAG AA no Laranja e Unificação Visual — Plano de Implementação

> **Para trabalhadores agênticos:** SUB-SKILL OBRIGATÓRIA: Use `superpowers:subagent-driven-development` (recomendado) ou `superpowers:executing-plans` para implementar este plano tarefa por tarefa. Os passos usam caixas de seleção (`- [ ]`) para rastreamento.

**Objetivo:** Corrigir todas as falhas de contraste WCAG 2.2 AA envolvendo `#E3630D`, unificar a fonte de corpo em `Source Sans 3` (conforme `PARA_IA.md` §3) mantendo `Big Shoulders Display` nos títulos, e alinhar cabeçalho e botões entre `_base/site.css`, `_ferramentas/gerar_institucionais.py` e `sobre/index.html`.

**Arquitetura:** Alterações exclusivas nos geradores Python (`_ferramentas/gerar_*.py`), folhas de estilo base (`_base/*.css`) e `sobre/index.html` (única página institucional fora do gerador de institucionais), seguidas de regeneração na ordem canônica para manter o HTML publicado e o espelho `/canva/` sincronizados.

**Tech Stack:** Python 3.12 (`unittest`, `html.parser`), HTML/CSS estático sem framework, `_ferramentas/checar.py`, GitHub CLI (`gh`).

**Especificação / Diagnóstico:** Matriz comparativa de UX e auditoria WCAG 2.2 em navegador real (`1440×900` e `375×812`) sobre `https://labescola3d.github.io/prototipos/` (Issue #28).

## Restrições Globais

- Alterar geradores e CSS-base, nunca apenas os HTMLs gerados.
- Ordem canônica de regeneração: `gerar_produtos.py` → `gerar_manuais.py` → `gerar_institucionais.py` → `gerar_paginas.py` → `gerar_canva.py`.
- Preservar `Big Shoulders Display` nos títulos (revisão tipográfica de título em suspenso). Não tocar em `_ferramentas/gerar_identidade.py` nem em `_ferramentas/test_gerar_identidade.py`.
- Manter compatibilidade com o espelho `/canva/` (`_ferramentas/gerar_canva.py`): blocos `@media` em `gerar_institucionais.py` devem permanecer simples e sem aninhamento profundo para que a regex de remoção em `render_institucional()` funcione.
- Política de colaboração v1 (`AGENTS.md`): ramo `dev-1/28-unificar-contraste-visual`, Conventional Commits em português terminando com `Assisted-by: <ferramenta> (<modelo>)`, zero dados pessoais, e-mail oficial apenas `labescola3d@gmail.com`, nunca dar merge direto na `main`.

## Foco de Revisão

1. Texto branco (`#FFFFFF` ou `#fff`) sobre laranja `#E3630D` escondido em classes fora de `.card .tipo`/`.frase` (`.baixar-bloco .botao`, `.selo`, `.botao` institucional e `.st.alfa` em `sobre/index.html`) → coberto por `test_botoes_e_selos_respeitam_contraste_aa`.
2. Quebra do espelho `/canva/` para páginas institucionais caso `@media` ou seletores importados de `gerar_institucionais.py` e `gerar_produtos.cabecalho_simples()` mudem de formato → coberto por `test_gerar_canva.py`.
3. Remoção acidental de `Big Shoulders Display` ao substituir `Roboto` por `Source Sans 3` → coberto por `test_fonte_de_corpo_unificada_em_source_sans_3`.
4. Regressão no cabeçalho móvel (`375 px`) ou perda do destaque de link ativo em `cabecalho_simples()` e `sobre/index.html` → coberto por `test_cabecalho_e_botoes_institucionais_alinhados_ao_site` e conferência em `browser` (`375×812`).
5. Dessincronização entre geradores/CSS e HTMLs commitados (falha no CI `git diff --exit-code -- '*.html'`) → coberto pela Task 4.

---

### Task 1: Contraste WCAG AA em botões e selos laranjas

**Arquivos:**
- Modificar: `_ferramentas/test_checar.py`
- Modificar: `_base/produto.css:6`
- Modificar: `_ferramentas/gerar_institucionais.py:20,33`
- Modificar: `sobre/index.html:14,20`

**Interfaces:**
- Consome: tokens `--laranja-texto: #B34D00` (`_base/site.css`), `--roxo: #3026AD`, `--branco: #FFFFFF`.
- Produz: regra automatizada `TestChecar.test_botoes_e_selos_respeitam_contraste_aa`.

- [ ] **Step 1: Escrever o teste que falha (RED)**

Adicionar `test_botoes_e_selos_respeitam_contraste_aa` em `_ferramentas/test_checar.py` verificando que:
- `_base/produto.css` define `.baixar-bloco .botao` com `var(--laranja-texto)` e `border: 2px solid var(--branco)`;
- `_ferramentas/gerar_institucionais.py` não contém `background:#E3630D;color:#fff`;
- `sobre/index.html` não contém `background:#E3630D;color:#fff` nem `.st.alfa{color:#E3630D}`.

- [ ] **Step 2: Rodar o teste e confirmar falha**

Executar: `py -I -X utf8 -m unittest _ferramentas/test_checar.py`
Esperado: FAIL em `test_botoes_e_selos_respeitam_contraste_aa`.

- [ ] **Step 3: Aplicar as correções mínimas (GREEN)**

- Em `_base/produto.css` linha 6: `.baixar-bloco .botao { background: var(--laranja-texto); color: var(--branco); border: 2px solid var(--branco); }` (`5,28:1` texto + `10,1:1` borda).
- Em `_ferramentas/gerar_institucionais.py`: `.selo` com `border:1px solid #3026AD;color:#3026AD;background:transparent` e `.botao` com `background:#3026AD;color:#F2F2F2`.
- Em `sobre/index.html`: `.selo` com `border:1px solid #3026AD;color:#3026AD;background:transparent` e `.st.alfa{color:#B34D00}`.

- [ ] **Step 4: Rodar os testes e confirmar passagem**

Executar: `py -I -X utf8 -m unittest _ferramentas/test_checar.py`
Esperado: PASS.

- [ ] **Step 5: Commit**

```bash
git add _ferramentas/test_checar.py _base/produto.css _ferramentas/gerar_institucionais.py sobre/index.html
git commit -m "fix(acessibilidade): garante contraste AA em botoes e selos laranjas" -m "Assisted-by: Antigravity (Gemini 4 Neon)"
```

---

### Task 2: Unificar fonte de corpo para Source Sans 3

**Arquivos:**
- Modificar: `_ferramentas/test_checar.py`
- Modificar: `_base/site.css:17`
- Modificar: `_ferramentas/gerar_produtos.py:344-345`
- Modificar: `_ferramentas/gerar_canva.py:43,117`

**Interfaces:**
- Consome: constante `FONTES` em `_ferramentas/gerar_produtos.py` e `--corpo` em `_base/site.css`.
- Produz: `FONTES` carregando `Big+Shoulders+Display` e `Source+Sans+3`; teste `test_fonte_de_corpo_unificada_em_source_sans_3`.

- [ ] **Step 1: Escrever o teste que falha (RED)**

Adicionar `test_fonte_de_corpo_unificada_em_source_sans_3` em `_ferramentas/test_checar.py` garantindo `Source Sans 3` em `--corpo` de `_base/site.css`, `Source+Sans+3` (sem `Roboto`) em `FONTES` de `gerar_produtos.py`, e ausência de `Roboto` em `gerar_canva.py`, preservando `Big Shoulders Display`.

- [ ] **Step 2: Rodar o teste e confirmar falha**

Executar: `py -I -X utf8 -m unittest _ferramentas/test_checar.py`
Esperado: FAIL em `test_fonte_de_corpo_unificada_em_source_sans_3`.

- [ ] **Step 3: Atualizar CSS e geradores (GREEN)**

- `_base/site.css`: `--corpo: "Source Sans 3", sans-serif;`
- `_ferramentas/gerar_produtos.py`: `FONTES` com `Big+Shoulders+Display:wght@700;900&family=Source+Sans+3:wght@400;500;700&display=swap`
- `_ferramentas/gerar_canva.py`: `CSS_INDICE` e `_render_indice()` usando `"Source Sans 3"`.

- [ ] **Step 4: Rodar os testes e confirmar passagem**

Executar: `py -I -X utf8 -m unittest _ferramentas/test_checar.py`
Esperado: PASS.

- [ ] **Step 5: Commit**

```bash
git add _ferramentas/test_checar.py _base/site.css _ferramentas/gerar_produtos.py _ferramentas/gerar_canva.py
git commit -m "feat(tipografia): unifica fonte de corpo em Source Sans 3" -m "Assisted-by: Antigravity (Gemini 4 Neon)"
```

---

### Task 3: Unificar tokens visuais e cabeçalho entre site.css, institucionais e sobre/index.html

**Arquivos:**
- Modificar: `_ferramentas/test_checar.py`
- Modificar: `_ferramentas/gerar_produtos.py:362-369` (`cabecalho_simples`)
- Modificar: `_ferramentas/gerar_institucionais.py:14-41` (`CSS`)
- Modificar: `sobre/index.html:14,26`

**Interfaces:**
- Consome: `cabecalho_simples(raiz: str, ativo: str = "") -> str` (importada por `gerar_institucionais.py`, `gerar_identidade.py` e `gerar_canva.py`) e `CSS` em `gerar_institucionais.py` (importado por `gerar_canva.py`).
- Produz: cabeçalho e botões visuais unificados entre páginas geradas, institucionais e `sobre/index.html`; teste `test_cabecalho_e_botoes_institucionais_alinhados_ao_site`.

- [ ] **Step 1: Escrever o teste que falha (RED)**

Adicionar `test_cabecalho_e_botoes_institucionais_alinhados_ao_site` em `_ferramentas/test_checar.py` verificando que `cabecalho_simples("../", "Como usar")` usa `background:#F2F2F2`, `border-bottom:1px solid #3026AD` e `'Source Sans 3'`; que `gerar_institucionais.CSS` define `.selo` e `.botao` alinhados aos tokens de `site.css`; e que `sobre/index.html` acompanha o mesmo cabeçalho e `.selo`.

- [ ] **Step 2: Rodar o teste e confirmar falha**

Executar: `py -I -X utf8 -m unittest _ferramentas/test_checar.py`
Esperado: FAIL em `test_cabecalho_e_botoes_institucionais_alinhados_ao_site`.

- [ ] **Step 3: Alinhar cabeçalho, botões e selos (GREEN)**

Atualizar `cabecalho_simples()`, `gerar_institucionais.CSS` (preservando `@media(max-width:700px){...}` em bloco simples para `gerar_canva.py`) e `sobre/index.html`.

- [ ] **Step 4: Rodar os testes e confirmar passagem**

Executar: `py -I -X utf8 -m unittest _ferramentas/test_checar.py`
Esperado: PASS.

- [ ] **Step 5: Commit**

```bash
git add _ferramentas/test_checar.py _ferramentas/gerar_produtos.py _ferramentas/gerar_institucionais.py sobre/index.html
git commit -m "feat(design-system): unifica cabecalho e botoes institucionais ao site" -m "Assisted-by: Antigravity (Gemini 4 Neon)"
```

---

### Task 4: Regeneração canônica, verificação, inspeção no navegador e PR

**Arquivos:**
- Modificar (por geração): `index.html`, `catalogo/**`, `manuais/index.html`, `licenca/index.html`, `contribuir/index.html`, `em-obras/index.html`, `identidade/index.html`, `canva/**`.

- [ ] **Step 1: Regenerar todas as páginas na ordem canônica**

```powershell
py -I -X utf8 _ferramentas/gerar_produtos.py
py -I -X utf8 _ferramentas/gerar_manuais.py
py -I -X utf8 _ferramentas/gerar_institucionais.py
py -I -X utf8 _ferramentas/gerar_paginas.py
py -I -X utf8 _ferramentas/gerar_canva.py
```

- [ ] **Step 2: Rodar suíte completa e validador**

```powershell
py -I -X utf8 -m unittest discover -s _ferramentas
py -I -X utf8 _ferramentas/checar.py $(git ls-files '*.html')
```
Esperado: 100% PASS e saída 0.

- [ ] **Step 3: Commitar páginas regeneradas**

```bash
git add -A '*.html'
git commit -m "chore(build): regenera telas e espelho canva apos PR 1A" -m "Assisted-by: Antigravity (Gemini 4 Neon)"
```

- [ ] **Step 4: Simular CI, inspecionar no navegador (1440×900 e 375×812), revisar e abrir PR**

- Confirmar `git diff -- '*.html'` vazio após os testes.
- Conferir visualmente em servidor HTTP local com subagente `browser` (`1440×900` e `375×812`).
- Revisão independente do diff `main..HEAD` antes de abrir o PR.
- `git push -u origin dev-1/28-unificar-contraste-visual` e `gh pr create` com `Fecha #28`, sem dar merge.

---

## Próximo brainstorming (verificação de elementos visuais do manual no Canva)

Após fechar a Onda 1 (PR 1A), conduzir sessão de `/brainstorming` sobre o design `DAHblhmAM8A` (`manual de marca`, 54 páginas no Canva) para decidir em conjunto **como** e **onde** incorporar novos elementos visuais ao protótipo:

1. **Inspeção visual por lotes:** renderizar/inspecionar as páginas de *ELEMENTOS VISUAIS*, *Fundo*, *APLICAÇÃO* e os 4 quadros *antes e depois* + *Persona Profª. Márcia* no design `DAHblhmAM8A`.
2. **Inventário diferencial:** cruzar o que aparece nesse design contra o acervo já existente em `identidade/elementos/canva-2026/` (`brilho-4-pontas.svg`, `canto-cubo.svg`, `canto-icone.svg`, `chevrons_*.svg`, `faixas-diagonais_laranja.svg`, `linhas-circuito_laranja.svg`, `ondas-concentricas.svg`, `reticula-pontos_*.svg`) e `identidade/elementos/site-2024/`.
3. **Mapeamento por tela e objetivo de comunicação:** decidir onde cada elemento melhora leitura e hierarquia sem poluir a tela (ex.: substituir o `template.svg` atual em `.onda` na Home/Catálogo, marcar respiro entre blocos, destacar cartões de ação ou ilustrar a persona de uso), mantendo leveza (SVG/WebP ≤ 80 KB, regra 5/6 do `PARA_IA.md`), contraste WCAG AA e títulos sob decisão em suspenso.
4. **Prototipagem incremental:** abrir nova Issue e PR dedicado (`Onda 2`), validado por testes automatizados e conferência em `1440 px` e `375 px`.
