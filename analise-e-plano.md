# Análise da Especificação & Plano de Desenvolvimento
## Sistema de Gerenciamento de Receitas

> [!NOTE]
> Este documento foi produzido a partir da leitura integral de [writing-block.md](file:///home/daniellysantos/Documentos/Organizador_de_Receitas/writing-block.md) (2 261 linhas, 23 seções). Ele serve como **briefing completo** para que qualquer IA (ou desenvolvedor humano) possa implementar o projeto etapa por etapa, sem precisar reler a especificação original a cada sessão.

---

## 1. Resumo Executivo

**O que é:** Aplicação web pessoal para armazenar, organizar, pesquisar, importar e exportar receitas culinárias.

**Stack obrigatória:** Python 3.12+ · Flask · SQLAlchemy · SQLite · HTML5/CSS3/JS puro · Bootstrap 5 · Jinja2 · Pillow.

**O que NÃO usar:** React, Vue, Angular, Node.js, serviços externos pagos, APIs de IA (na v1).

**Escopo v1:** Cadastro manual, edição, exclusão lógica, ingredientes/passos/dicas estruturados, imagens, categorias hierárquicas, tags, subreceitas, duplicação, favoritos, pesquisa multi-campo, filtros combinados, importação JSON/Markdown/texto, exportação JSON/Markdown, backup completo com restauração, interface responsiva mobile-first. Sem autenticação na v1.

---

## 2. Análise de Requisitos — Lacunas e Ambiguidades Identificadas

Após leitura detalhada, identifiquei os seguintes pontos que a especificação **não define com clareza suficiente** ou que exigem decisão técnica antes da implementação:

### 2.1 Lacunas Funcionais

| # | Ponto | Onde aparece | Problema | Decisão sugerida |
|---|-------|-------------|----------|------------------|
| L1 | **Autenticação — escopo da v1** | §17.1 diz "preparar autenticação", §20.9 exige "senhas com hash" como critério de aceitação | Não está claro se a v1 deve ter tela de login funcional ou apenas a estrutura preparada | ✅ **NÃO implementar autenticação na v1.** Decisão da usuária. Preparar a estrutura (middleware, modelo User) para adição futura, mas sem tela de login nem `@login_required`. Remover Flask-Login das dependências obrigatórias. |
| L2 | **"Para fazer" no menu** | §3.2 lista "Para fazer" como item do menu | Não existe nenhuma outra menção a essa funcionalidade. O que seria? | ✅ **Interpretar como filtro de receitas com status "Não testada"**. É o único significado coerente com o modelo. |
| L3 | **Rendimento — campo "Texto" vs campos separados** | §4.2 lista "Rendimento" (Texto), "Quantidade do rendimento" (Número) e "Unidade do rendimento" (Texto) como campos separados, mas §14.1 só tem `yield_quantity` e `yield_unit` | Existem 3 campos na especificação funcional, mas só 2 no modelo de dados | ✅ **Usar apenas `yield_quantity` + `yield_unit`**. O "Rendimento texto" é redundante — a exibição concatena quantidade + unidade. |
| L4 | **Complemento vs Notes no ingrediente** | §4.3 define campo "Complemento" e "Observação" separados; §14.2 só tem `notes` | Dois campos na especificação funcional, um no modelo de dados | ✅ **Usar campo único `notes`** para complemento e observação. Decisão confirmada pela usuária. |
| L5 | **Imagem principal — campo `is_cover`** | §4.6 e §14.8 definem `is_cover` | Não especifica se deve haver constraint de unicidade (apenas 1 capa por receita) ou se é tratada apenas na aplicação | ✅ **Tratar na camada de aplicação** — ao definir uma nova capa, desmarcar a anterior. Sem constraint de banco. |
| L6 | **Lixeira — expiração automática** | §13 define lixeira lógica | Não menciona se receitas na lixeira expiram automaticamente após X dias | ✅ **Sem expiração automática.** Itens ficam na lixeira indefinidamente até exclusão manual. Decisão confirmada pela usuária. |
| L7 | **Backup automático — mecanismo de agendamento** | §18.1 pede backup diário automático | Flask não tem scheduler nativo. Precisa definir como agendar | ✅ **Usar APScheduler** (Flask-APScheduler) ou tarefa cron externa. Registrar no README. |
| L8 | **Checklist de ingredientes** | §16.3 pede "ao menos o checklist de ingredientes na visualização" | Não define onde salvar o estado do checklist (sessão? localStorage?) | ✅ **Usar localStorage no browser**. Não persiste no banco (conforme especificado: "não alterar dados permanentes"). |
| L9 | **Pesquisa sem acentos** | §8.3 exige ignorar acentos | SQLite não tem suporte nativo a collation sem acentos | ✅ **Criar coluna `normalized_name` (já prevista para ingredients)** e aplicar normalização (unicodedata + lower) em todos os campos pesquisáveis. Ou usar FTS5 com tokenizer unicode61. |
| L10 | **Formato das imagens exportadas** | §12.1 diz "incluídas em pacote ZIP com caminhos relativos" | Não define se as thumbnails também são exportadas ou apenas originais | ✅ **Exportar apenas originais**. Thumbnails são regeneradas na importação. |

### 2.2 Lacunas Técnicas

| # | Ponto | Decisão sugerida |
|---|-------|------------------|
| T1 | **UUID vs autoincrement para `recipes.id`** — spec diz TEXT UUID | ✅ Usar `uuid4()` como string. Consistente com a spec. |
| T2 | **Migrações — Alembic vs Flask-Migrate** | ✅ Flask-Migrate (wrapper do Alembic). Mais simples com Flask. |
| T3 | **Thumbnails — dimensões** | ✅ Original max 1920px largura; thumb 400×400 para cards; micro 100×100 para listagens. Formato WebP. |
| T4 | **Importação de texto — parser** | ✅ Regex + heurísticas simples. Sem IA. Fallback: todo o texto vai para "conteúdo não classificado". |
| T5 | **CSRF — qual biblioteca** | ✅ Flask-WTF (já listada na spec como opção). |
| T6 | **Hash de senha — algoritmo** | ⏭️ Adiado. Sem autenticação na v1. Quando implementar, usar Werkzeug `generate_password_hash` (pbkdf2). |
| T7 | **Paginação — server-side ou AJAX** | ✅ Server-side com query params. AJAX opcional para UX futura. |

### 2.3 Requisitos Implícitos (não escritos, mas necessários)

| # | Requisito implícito | Justificativa |
|---|---------------------|---------------|
| I1 | **Flash messages / sistema de notificações** | Spec pede "mensagens de erro e sucesso" (§20.8) mas não detalha mecanismo | 
| I2 | **Página 404 e 500 customizadas** | Templates listados na estrutura (§2.4) mas sem especificação de conteúdo |
| I3 | **Favicon** | Profissionalismo mínimo |
| I4 | **Loading states** | Operações de importação/backup podem demorar |
| I5 | **Confirmação de exclusão via modal** | Spec menciona "solicitar confirmação" várias vezes |
| I6 | **Seed de categorias iniciais** | Spec lista exemplos de categorias (§6.1) — útil ter um seed |
| I7 | **Validação de ciclos em categorias e receitas** | Spec exige "impedir ciclos" mas não descreve o algoritmo |
| I8 | **Tratamento de upload concorrente** | Nomes únicos com UUID resolvem colisões |

---

## 3. Modelo de Dados — Visão Consolidada

```mermaid
erDiagram
    recipes ||--o{ ingredients : "has many"
    recipes ||--o{ steps : "has many"
    recipes ||--o{ tips : "has many"
    recipes ||--o{ recipe_images : "has many"
    recipes ||--o{ recipe_tags : "has many"
    recipes ||--o{ cooking_notes : "has many"
    recipes }o--o| categories : "belongs to"
    recipes }o--o| recipes : "parent/child"
    steps ||--o{ step_images : "has many"
    tags ||--o{ recipe_tags : "has many"
    categories }o--o| categories : "parent/child"

    recipes {
        TEXT id PK "UUID"
        TEXT parent_recipe_id FK "NULL = principal"
        TEXT title "Obrigatório"
        TEXT description
        INTEGER category_id FK
        REAL yield_quantity
        TEXT yield_unit
        INTEGER prep_minutes
        INTEGER cook_minutes
        INTEGER rest_minutes
        TEXT difficulty "facil|medio|dificil"
        TEXT status "nao_testada|testada|aprovada|em_ajuste"
        BOOLEAN favorite "default false"
        TEXT source_type
        TEXT source_url
        TEXT source_author
        DATETIME created_at
        DATETIME updated_at
        DATETIME deleted_at "NULL = ativa"
    }

    ingredients {
        INTEGER id PK
        TEXT recipe_id FK
        TEXT group_name
        REAL quantity
        TEXT unit
        TEXT name
        TEXT normalized_name
        TEXT notes
        INTEGER sort_order
    }

    steps {
        INTEGER id PK
        TEXT recipe_id FK
        TEXT title
        TEXT instructions "Obrigatório"
        INTEGER duration_minutes
        REAL temperature
        TEXT temperature_unit
        TEXT notes
        INTEGER sort_order
    }

    tips {
        INTEGER id PK
        TEXT recipe_id FK
        TEXT type "dica|substituicao|conservacao|..."
        TEXT content
        INTEGER sort_order
    }

    categories {
        INTEGER id PK
        INTEGER parent_id FK
        TEXT name
        TEXT description
        INTEGER sort_order
        DATETIME created_at
    }

    tags {
        INTEGER id PK
        TEXT name
        TEXT normalized_name "UNIQUE"
        TEXT color
        DATETIME created_at
    }

    recipe_tags {
        TEXT recipe_id FK
        INTEGER tag_id FK
    }

    recipe_images {
        INTEGER id PK
        TEXT recipe_id FK
        TEXT file_path
        TEXT thumbnail_path
        TEXT caption
        BOOLEAN is_cover
        INTEGER sort_order
        DATETIME created_at
    }

    step_images {
        INTEGER id PK
        INTEGER step_id FK
        TEXT file_path
        TEXT caption
        INTEGER sort_order
    }

    cooking_notes {
        INTEGER id PK
        TEXT recipe_id FK
        TEXT title
        TEXT content
        DATE test_date
        DATETIME created_at
    }
```

> [!IMPORTANT]
> Adicionei `thumbnail_path` em `recipe_images` (não está na spec original mas é necessário para a funcionalidade de thumbnails descrita em §4.6 regra 7). **A spec deve ser tratada como mínimo, não máximo**, para o schema.

---

## 4. Plano de Desenvolvimento — 10 Etapas Detalhadas

Cada etapa abaixo contém: **objetivo, tarefas atômicas, arquivos a criar/modificar, dependências, critério de conclusão e armadilhas**.

---

### ETAPA 1 — Estrutura Inicial e Configuração
**Objetivo:** Projeto Flask funcional, banco de dados criado, aplicação inicia sem erros.

**Tarefas:**
1. Criar estrutura de diretórios conforme §2.4
2. Criar `requirements.txt` com todas as dependências:
   - Flask, Flask-SQLAlchemy, Flask-Migrate, Flask-WTF, Pillow, python-markdown, python-dotenv
3. Criar `app/__init__.py` — factory pattern (`create_app()`)
4. Criar `app/config.py` — configurações via variáveis de ambiente
5. Criar `.env.example` com todas as variáveis (§19.3)
6. Criar TODOS os modelos SQLAlchemy (§14.1–14.10) — **todos de uma vez**, mesmo que a UI venha depois
7. Configurar Flask-Migrate e gerar migração inicial
8. Criar `run.py`
9. Criar `app/templates/base.html` com Bootstrap 5 (CDN inicialmente, depois local)
10. Criar `app/static/css/style.css` com variáveis CSS para a identidade visual (§3.1)
11. Criar `app/static/images/default-recipe.webp`
12. Configurar PRAGMA foreign_keys = ON no evento `connect` do SQLAlchemy
13. Criar `.gitignore`
14. Criar `README.md` inicial

**Arquivos criados:** ~20 arquivos  
**Dependências:** Nenhuma  
**Critério:** `python run.py` inicia sem erros; `flask db upgrade` cria todas as tabelas; verificável com `sqlite3 instance/recipes.db ".tables"`

> [!WARNING]
> **Armadilha comum:** A IA pode querer criar apenas os modelos que serão usados na Etapa 2. **NÃO FAZER ISSO.** Criar todos os modelos agora evita migrações conflitantes depois. Os modelos já estão 100% definidos na spec.

---

### ETAPA 2 — Cadastro, Visualização e Edição de Receitas
**Objetivo:** CRUD completo de receitas com ingredientes, passos e dicas estruturados.

**Tarefas:**
1. Criar Blueprint `recipes` em `app/routes/recipes.py`
2. Criar `app/services/recipe_service.py` — lógica de negócio separada das rotas
3. Criar `app/templates/recipes/form.html` — formulário com seções:
   - Informações gerais (título, descrição, rendimento, tempos, dificuldade, status, fonte)
   - Ingredientes dinâmicos (adicionar/remover/reordenar via JS)
   - Passos dinâmicos (adicionar/remover/reordenar via JS)
   - Dicas dinâmicas (adicionar/remover/reordenar via JS)
4. Criar `app/static/js/recipe-form.js`:
   - Adicionar/remover linhas de ingredientes sem reload
   - Drag-and-drop para reordenação (SortableJS via CDN ou implementação manual)
   - Validação client-side mínima (título obrigatório)
   - Aviso de saída com alterações não salvas (`beforeunload`)
5. Criar `app/templates/recipes/detail.html` — visualização completa
6. Criar `app/templates/recipes/list.html` — listagem básica (cards simples)
7. Implementar rotas:
   - `GET /recipes/new` → formulário
   - `POST /recipes/new` → criar
   - `GET /recipes/<id>` → visualizar
   - `GET /recipes/<id>/edit` → editar
   - `POST /recipes/<id>/edit` → salvar
8. Implementar endpoints API para operações AJAX:
   - `POST /api/recipes/<id>/ingredients` (adicionar)
   - `PUT /api/ingredients/<id>` (editar)
   - `DELETE /api/ingredients/<id>` (excluir)
   - `POST /api/recipes/<id>/ingredients/reorder`
   - Idem para steps e tips
9. Implementar flash messages para feedback
10. Implementar validação backend (título obrigatório, tipos de dados)

**Arquivos criados:** ~8 arquivos  
**Dependências:** Etapa 1  
**Critério:** Cadastrar receita com 5+ ingredientes (incluindo grupos), 4+ passos, 2+ dicas → visualizar → editar título e reordenar ingredientes → salvar → recarregar página → dados persistem.

> [!WARNING]
> **Armadilha:** A IA tende a concatenar ingredientes em um único campo de texto. Os ingredientes DEVEM ser registros individuais na tabela `ingredients`, com quantidade, unidade, nome e complemento separados.

---

### ETAPA 3 — Categorias e Tags
**Objetivo:** Gerenciamento completo de categorias hierárquicas e tags com associação a receitas.

**Tarefas:**
1. Criar Blueprint `categories` em `app/routes/categories.py`
2. Criar Blueprint `tags` em `app/routes/tags.py`
3. Criar `app/templates/categories/list.html` — exibição em árvore
4. Criar `app/templates/tags/list.html` — lista com cores e contagem
5. Implementar CRUD de categorias:
   - Criar/editar/excluir
   - Subcategorias (parent_id)
   - Validação de ciclos (uma categoria não pode ser filha de si mesma ou de seus descendentes)
   - Validação de nomes únicos no mesmo nível
   - Reordenação
   - Contagem de receitas por categoria
   - Ao excluir categoria em uso: modal perguntando destino das receitas
6. Implementar CRUD de tags:
   - Criar/editar/excluir
   - Normalização (lower + strip + unidecode)
   - Validação de duplicatas por `normalized_name`
   - Cor opcional
   - Contagem de receitas
7. Atualizar formulário de receita (Etapa 2):
   - Dropdown de categorias (com hierarquia visual)
   - Seletor de tags (múltiplas, com autocomplete/criação inline)
8. Atualizar visualização de receita: exibir categoria e tags
9. Script de seed com categorias iniciais (§6.1)

**Arquivos criados/modificados:** ~6 arquivos  
**Dependências:** Etapa 2  
**Critério:** Criar árvore Doces→Bolos, Doces→Tortas; criar tags "fácil", "rápida"; associar a uma receita; visualizar; excluir categoria com receitas → sistema pede destino.

---

### ETAPA 4 — Subreceitas e Duplicação
**Objetivo:** Hierarquia de receitas, duplicação e desvinculação funcionando.

**Tarefas:**
1. Atualizar `recipe_service.py`:
   - Criar subreceita (preencher `parent_recipe_id`)
   - Validação anti-ciclo (receita não pode ser pai de si mesma, nem criar loop)
   - Duplicação completa (deep copy de ingredientes, passos, dicas, tags, categoria; copiar arquivos de imagens fisicamente)
   - Desvinculação (`parent_recipe_id = NULL`)
2. Atualizar rotas:
   - `POST /recipes/<id>/duplicate`
   - `POST /recipes/<id>/subrecipes` (criar subreceita)
   - `POST /recipes/<id>/unlink` (desvincular)
3. Atualizar `detail.html`:
   - Seção "Variações e subreceitas" com cards
   - Botão "Adicionar subreceita"
   - Breadcrumb mostrando hierarquia
4. Atualizar formulário:
   - Campo para selecionar receita pai (opcional)
5. Atualizar regras de exclusão:
   - Ao excluir receita com subreceitas: aviso + opção de desvincular
   - Subreceitas não são excluídas automaticamente

**Arquivos criados/modificados:** ~5 arquivos  
**Dependências:** Etapa 2  
**Critério:** Criar "Bolo de cenoura" → duplicar como "Bolo de cenoura fit" → vincular como subreceita → criar sub-subreceita → editar sub sem alterar pai → desvincular → verificar independência total.

---

### ETAPA 5 — Imagens
**Objetivo:** Upload, processamento, galeria e exclusão segura de imagens.

**Tarefas:**
1. Criar `app/services/image_service.py`:
   - Validação real do arquivo (magic bytes, não só extensão)
   - Redimensionamento (max 1920px largura)
   - Geração de thumbnail (400×400)
   - Conversão para WebP (otimização)
   - Nomes únicos (UUID)
   - Organização em `instance/uploads/recipes/<recipe_uuid>/`
2. Criar Blueprint `uploads` em `app/routes/uploads.py`
3. Criar `app/static/js/image-upload.js`:
   - Preview antes do upload
   - Drag-and-drop
   - Reordenação
   - Definir capa
   - Excluir
4. Atualizar formulário de receita: seção de imagens
5. Atualizar visualização: galeria de imagens com lightbox simples
6. Implementar imagens de passos:
   - Upload vinculado ao step_id
   - Exibição na visualização do passo
7. Implementar exclusão segura:
   - Verificar se arquivo não está vinculado a outro registro antes de deletar fisicamente
8. Servir imagens com rota Flask (ou static, dependendo do deploy)

**Arquivos criados/modificados:** ~5 arquivos  
**Dependências:** Etapa 2  
**Critério:** Fazer upload de 3 imagens → definir capa → reordenar → adicionar imagem a um passo → reiniciar app → imagens permanecem → excluir receita logicamente → imagens preservadas → excluir permanentemente → arquivos removidos.

---

### ETAPA 6 — Biblioteca, Pesquisa e Filtros
**Objetivo:** Página inicial, biblioteca com cards, pesquisa multi-campo, filtros combinados, ordenação e paginação.

**Tarefas:**
1. Criar Blueprint `main` em `app/routes/main.py` — página inicial
2. Criar `app/templates/index.html`:
   - Campo de pesquisa global
   - Botão adicionar receita
   - Atalhos para categorias
   - Receitas recentes
   - Contador total
3. Criar `app/services/search_service.py`:
   - Pesquisa em: título, descrição, ingredientes, complementos, tags, categorias, dicas, instruções
   - Normalização: `unicodedata.normalize('NFD') + strip accents + lower`
   - Suporte a múltiplos termos (AND entre palavras)
   - Correspondência parcial (LIKE %term%)
   - Considerar FTS5 se performance for problema
4. Atualizar `app/templates/recipes/list.html`:
   - Modo grade (cards) e modo lista
   - Cards com: imagem, título, categoria, tags, tempo, indicadores
   - Filtros laterais/superiores:
     - Categoria (com subcategorias)
     - Tags (AND/OR toggle)
     - Status
     - Favoritas
     - Dificuldade
     - Tempo de preparo (range)
     - Tipo (principal/subreceita)
     - Ingredientes (multi-input)
   - Ordenação (8 opções conforme §8.6)
   - Paginação server-side (20/página, configurável)
   - Contagem de resultados
   - Estado vazio amigável
5. Criar `app/static/js/search.js`:
   - Atualização de filtros sem reload completo (fetch + replace)
   - Limpeza de filtros
6. Implementar endpoint `GET /api/search` com todos os parâmetros (§15.7)
7. Menu principal completo (§3.2):
   - Desktop: lateral ou superior
   - Mobile: compacto com itens prioritários

**Arquivos criados/modificados:** ~7 arquivos  
**Dependências:** Etapas 2, 3, 5  
**Critério:** Ter 10+ receitas → pesquisar "cenoura" → encontrar por título E por ingrediente → filtrar por categoria "Doces" + tag "fácil" → ordenar por mais recentes → paginar → pesquisar "chocolate cenoura" → encontrar receita que tem um no título e outro nos ingredientes.

---

### ETAPA 7 — Importação e Exportação
**Objetivo:** Importar receitas de JSON/Markdown/texto; exportar individual e biblioteca completa; restauração.

**Tarefas:**
1. Criar `app/services/import_service.py`:
   - Parser JSON: validação de schema, mapeamento para modelos, campos opcionais com defaults
   - Parser Markdown: regex para seções (##), listas de ingredientes, passos numerados, grupos (###)
   - Parser texto: heurísticas simples (detectar listas, números, palavras-chave como "ingredientes", "modo de preparo")
   - Verificação de duplicatas por título normalizado
   - Preview/review structure (retorna dict para a tela de revisão)
2. Criar `app/services/export_service.py`:
   - Exportar receita individual → JSON
   - Exportar receita individual → Markdown
   - Exportar receita + imagens → ZIP
   - Exportar biblioteca completa → ZIP com estrutura definida (§12.2)
3. Criar `app/services/backup_service.py`:
   - Backup completo (banco + imagens + manifest)
   - Restauração com validação e transação
   - Backup de segurança antes de restaurar
4. Criar Blueprint `imports` em `app/routes/imports.py`
5. Criar Blueprint `exports` em `app/routes/exports.py`
6. Criar `app/templates/imports/upload.html` — seleção de arquivo/texto
7. Criar `app/templates/imports/review.html`:
   - Exibição dos dados interpretados
   - Campos editáveis
   - Área de "conteúdo não classificado"
   - Aviso de duplicatas
   - Botão confirmar/cancelar
8. Criar `app/static/js/import.js` — interação da tela de revisão
9. Implementar todas as rotas de importação/exportação (§15.6)

**Arquivos criados/modificados:** ~10 arquivos  
**Dependências:** Etapas 2, 3, 4, 5  
**Critério:** Importar o JSON exemplo da spec → revisar → confirmar → receita aparece na biblioteca com todos os dados → exportar como JSON → comparar → importar Markdown exemplo → revisar → confirmar → exportar biblioteca completa → apagar banco → restaurar → tudo de volta incluindo subreceitas e imagens.

---

### ETAPA 8 — Lixeira e Segurança
**Objetivo:** Exclusão lógica com lixeira funcional; proteções de segurança (CSRF, validação, escape).

**Tarefas:**
1. Implementar exclusão lógica:
   - `POST /recipes/<id>/delete` → preenche `deleted_at`
   - Todas as queries de listagem/pesquisa filtram `deleted_at IS NULL`
   - `POST /recipes/<id>/restore` → `deleted_at = NULL`
   - Exclusão permanente: exige confirmação, verifica relacionamentos, remove imagens órfãs
2. Criar `app/templates/recipes/trash.html`:
   - Lista de receitas excluídas
   - Botões restaurar / excluir permanentemente
   - Data de exclusão
3. ~~Autenticação~~ — **REMOVIDA da v1** por decisão da usuária. Não implementar login, Flask-Login, nem modelo User. Preparar para adição futura mantendo rotas em blueprints.
4. Implementar segurança:
   - CSRF via Flask-WTF em todos os formulários
   - Escape de HTML (Jinja2 faz por padrão com `{{ }}`)
   - Validação backend em todas as rotas POST/PUT
   - Queries parametrizadas (SQLAlchemy faz por padrão)
   - Validação de UUIDs nos parâmetros de rota
   - Mensagens de erro genéricas na interface
5. Criar páginas de erro: `404.html`, `500.html`

**Arquivos criados/modificados:** ~8 arquivos  
**Dependências:** Etapas 2-7  
**Critério:** Excluir receita → aparece na lixeira → restaurar → volta à biblioteca → excluir permanentemente → dados e imagens removidos → CSRF ativo em todos os formulários → validação backend rejeita dados inválidos.

---

### ETAPA 9 — Responsividade e Acabamento
**Objetivo:** Interface polida e funcional em desktop, tablet e celular.

**Tarefas:**
1. Criar `app/static/css/responsive.css`:
   - Breakpoints: mobile (<576px), tablet (576-991px), desktop (≥992px)
   - Cards: 1 coluna mobile, 2 tablet, 3-4 desktop
   - Formulário: coluna única mobile, multi-coluna desktop
   - Menu: compacto mobile (offcanvas Bootstrap), lateral/topo desktop
   - Tabelas: substituir por cards em mobile
   - Botões: área de toque mínima 44×44px
2. Revisar todos os templates:
   - Eliminar rolagem horizontal
   - Verificar imagens adaptáveis
   - Verificar modais de confirmação
   - Verificar flash messages (posicionamento)
3. Implementar navegação mobile inferior:
   - Receitas, Pesquisa, Favoritas, Adicionar
4. Implementar estados vazios:
   - Biblioteca vazia
   - Pesquisa sem resultados
   - Lixeira vazia
   - Categoria sem receitas
5. Checklist de ingredientes na visualização (§16.3):
   - Checkbox visual ao lado de cada ingrediente
   - Estado em localStorage
   - Reset ao sair da receita
6. Melhorar formulários mobile:
   - Inputs com tamanho adequado
   - Labels claros
   - Feedback de validação visível
7. Polimento visual:
   - Tipografia
   - Espaçamento
   - Consistência de ícones (Bootstrap Icons)
   - Transições suaves

**Arquivos criados/modificados:** ~10 arquivos  
**Dependências:** Etapas 1-8  
**Critério:** Testar em Chrome DevTools com tamanhos 375px (iPhone), 768px (iPad), 1280px (desktop) → tudo funcional sem overflow horizontal → formulário de receita utilizável no celular → modais funcionais → checklist de ingredientes funciona.

---

### ETAPA 10 — Backup Automático, Docker e Documentação
**Objetivo:** Backup agendado, containerização e documentação completa.

**Tarefas:**
1. Implementar backup automático:
   - Agendamento via APScheduler (ou cron, documentar ambas opções)
   - Retenção configurável (padrão 30 backups)
   - Backup manual via interface (Configurações)
   - Download de backup
   - Restauração via interface
2. Criar `app/routes/settings.py` e `app/templates/settings/index.html`:
   - Configuração de backup (frequência, retenção)
   - Download de backup
   - Restauração
   - Informações do sistema (versão, total de receitas, espaço usado)
3. Criar `Dockerfile`:
   - Base: python:3.12-slim
   - Copiar app
   - Instalar dependências
   - Expor porta
   - Volume para instance/ e backups/
4. Criar `docker-compose.yml`:
   - Serviço da aplicação
   - Volumes persistentes
   - Variáveis de ambiente
5. Documentar `README.md`:
   - Descrição do projeto
   - Requisitos
   - Instalação local (Linux/Windows/macOS)
   - Instalação Docker
   - Configuração
   - Uso
   - Estrutura do projeto
   - Decisões técnicas tomadas
   - Licença

**Arquivos criados/modificados:** ~6 arquivos  
**Dependências:** Etapas 1-9  
**Critério:** Backup automático executa → verificar que inclui banco + imagens → fazer download → restaurar em instância limpa → tudo funciona → `docker compose up` → aplicação acessível → dados persistem após `docker compose down && docker compose up`.

---

## 5. Dependências entre Etapas

```mermaid
flowchart LR
    E1["1. Estrutura"] --> E2["2. Receitas CRUD"]
    E2 --> E3["3. Categorias/Tags"]
    E2 --> E4["4. Subreceitas"]
    E2 --> E5["5. Imagens"]
    E3 --> E6["6. Biblioteca/Pesquisa"]
    E4 --> E6
    E5 --> E6
    E2 --> E7["7. Import/Export"]
    E3 --> E7
    E4 --> E7
    E5 --> E7
    E6 --> E8["8. Lixeira/Segurança"]
    E7 --> E8
    E8 --> E9["9. Responsividade"]
    E9 --> E10["10. Backup/Docker/Docs"]
```

> [!TIP]
> **Etapas 3, 4 e 5 podem ser desenvolvidas em paralelo** após a Etapa 2. Se uma IA está trabalhando sequencialmente, a ordem 3→4→5 é a sugerida, mas não há dependência forte entre elas.

---

## 6. Dependências Python (`requirements.txt`)

```
Flask>=3.0
Flask-SQLAlchemy>=3.1
Flask-Migrate>=4.0
Flask-WTF>=1.2
Pillow>=10.0
Markdown>=3.5
python-dotenv>=1.0
APScheduler>=3.10
WTForms>=3.1
```

---

## 7. Regras de Ouro para a IA Desenvolvedora

> [!CAUTION]
> Estas regras existem porque IAs frequentemente falham nestes pontos específicos. A IA desenvolvedora DEVE ler esta seção antes de cada etapa.

### ❌ NÃO FAÇA
1. **Não concatene ingredientes em um campo de texto.** Cada ingrediente é uma LINHA na tabela `ingredients`.
2. **Não crie botões decorativos.** Todo botão deve ter funcionalidade real.
3. **Não use dados hardcoded/mockados.** Tudo vem do banco.
4. **Não compartilhe dados entre receitas.** Subreceitas têm seus PRÓPRIOS ingredientes, passos, etc.
5. **Não implemente versionamento/histórico.** A spec proíbe explicitamente.
6. **Não sobrescreva código funcional** ao implementar uma nova etapa.
7. **Não ignore a responsividade.** Teste em 375px desde a Etapa 2.
8. **Não use `innerHTML` com dados do usuário** sem sanitizar. Risco de XSS.
9. **Não esqueça o `PRAGMA foreign_keys = ON`.** SQLite desativa FKs por padrão.
10. **Não importe bibliotecas extras** sem necessidade. A stack está definida.

### ✅ FAÇA
1. **Crie TODOS os modelos na Etapa 1**, mesmo que a UI venha depois.
2. **Teste cada etapa antes de avançar.** O critério de conclusão é inegociável.
3. **Use flash messages** para feedback de sucesso/erro.
4. **Use transações** para operações multi-tabela.
5. **Normalize strings** (lower + strip accent) para pesquisa e comparações.
6. **Gere UUIDs** para receitas e nomes de arquivo de imagem.
7. **Valide no backend** mesmo que haja validação no frontend.
8. **Registre decisões técnicas** no README.
9. **Use blueprints** para separar rotas.
10. **Use services** para separar lógica de negócio das rotas.

---

## 8. Checklist de Aceite Final

Antes de declarar o projeto concluído, verificar TODOS os itens abaixo (mapeados da §20 da especificação original):

- [ ] Criar receita com apenas título
- [ ] Criar receita completa com todos os campos
- [ ] Ingredientes estruturados com grupos
- [ ] Passos com reordenação
- [ ] Dicas com tipos
- [ ] Upload de imagens com capa
- [ ] Subreceitas multi-nível
- [ ] Duplicação com independência total
- [ ] Desvinculação de subreceita
- [ ] Categorias hierárquicas
- [ ] Tags com deduplicação
- [ ] Pesquisa multi-campo sem acentos
- [ ] Filtros combinados AND/OR
- [ ] Paginação
- [ ] Importação JSON com revisão
- [ ] Importação Markdown com revisão
- [ ] Importação texto com revisão
- [ ] Exportação JSON individual
- [ ] Exportação Markdown individual
- [ ] Exportação completa da biblioteca
- [ ] Restauração completa
- [ ] Exclusão lógica + lixeira
- [ ] Exclusão permanente segura
- [ ] ~~Login funcional~~ (removido da v1)
- [ ] CSRF ativado
- [ ] Responsivo mobile/tablet/desktop
- [ ] Backup automático
- [ ] Docker funcional
- [ ] README completo

---

## 9. Instruções de Início para a IA Desenvolvedora

Ao iniciar o desenvolvimento, a IA DEVE:

1. **Ler este documento inteiro** antes de escrever qualquer código.
2. **Ler a [especificação original](file:///home/daniellysantos/Documentos/Organizador_de_Receitas/writing-block.md)** nas seções relevantes à etapa atual.
3. **Seguir a ordem das etapas** (1→2→3→...→10).
4. **Nunca pular uma etapa** ou marcar como concluída sem satisfazer o critério.
5. **Ao iniciar cada etapa**, ler o código existente para entender o estado atual.
6. **Ao concluir cada etapa**, executar `python run.py` e testar manualmente os critérios.
7. **Se encontrar uma decisão não especificada**, adotar a solução mais simples e documentar no README.
8. **Se uma etapa estiver muito grande**, divida em sub-etapas, mas não altere a ordem.

**Primeira ação:** Executar a Etapa 1.
