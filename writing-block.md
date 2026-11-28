# DOCUMENTAÇÃO TÉCNICA E FUNCIONAL
# Sistema de Gerenciamento de Receitas

**Versão do documento:** 1.0  
**Tipo de projeto:** Aplicação web responsiva  
**Idioma:** Português brasileiro  
**Objetivo:** Gerenciamento pessoal de receitas culinárias  
**Stack obrigatória:** Python, Flask, HTML, CSS, JavaScript e SQLite.

---

# 1. VISÃO GERAL DO PROJETO

## 1.1. Objetivo

Desenvolver uma aplicação web responsiva para armazenar, cadastrar, organizar, pesquisar, visualizar, editar, importar e exportar receitas culinárias.

A aplicação deverá funcionar tanto em computadores quanto em dispositivos móveis, permitindo utilizar o sistema confortavelmente durante o preparo de alimentos.

O sistema deverá funcionar como uma biblioteca pessoal de receitas, com estrutura de dados organizada e independente para cada receita.

Não deverá ser apenas um editor de textos. Cada receita será composta por informações estruturadas, incluindo:

- Informações gerais.
- Ingredientes.
- Grupos de ingredientes.
- Modo de preparo.
- Passos individuais.
- Dicas adicionais.
- Imagens.
- Categorias.
- Tags.
- Receitas relacionadas e subreceitas.
- Informações sobre origem e autoria.

A aplicação deverá priorizar facilidade de utilização, simplicidade de manutenção e preservação dos dados.

## 1.2. Princípios fundamentais

A implementação deverá respeitar os seguintes princípios:

1. Toda receita deve ser armazenada de maneira estruturada.
2. Ingredientes, passos e dicas devem ser registros independentes, não um único campo de texto.
3. Cada receita deverá ser independente das demais.
4. Uma receita poderá possuir várias subreceitas.
5. Subreceitas serão receitas completas e independentes, não apenas alterações da receita original.
6. Não deverá existir histórico de versões ou de edições.
7. Deverá ser possível duplicar uma receita para facilitar a criação de variações.
8. Todas as informações deverão ser editáveis individualmente.
9. A exclusão de receitas deverá utilizar lixeira lógica.
10. O sistema deverá permitir exportação e restauração dos dados.
11. A interface deverá ser responsiva desde o início.
12. A aplicação não deverá depender de serviços pagos ou APIs externas para funcionar.

## 1.3. Escopo

O projeto será dividido em três níveis de funcionalidades.

### Obrigatórias na primeira versão

- Cadastro manual de receitas.
- Edição e exclusão de receitas.
- Ingredientes estruturados.
- Modo de preparo dividido em passos.
- Dicas adicionais.
- Upload e gerenciamento de imagens.
- Categorias e subcategorias.
- Tags.
- Pesquisa por título, ingredientes, descrição e tags.
- Filtros combinados.
- Receitas principais e subreceitas.
- Duplicação de receitas.
- Favoritas.
- Lixeira.
- Importação de JSON.
- Importação de Markdown.
- Exportação de receitas.
- Backup completo.
- Interface responsiva.

### Funcionalidades posteriores

- Importação de PDF e DOCX.
- Importação de imagens com OCR.
- Importação de receitas por URL.
- Extração assistida por inteligência artificial.
- Lista de compras.
- Ajuste automático de porções.
- Modo cozinha.
- Registro de testes das receitas.
- Geração de PDF para impressão.
- Sugestão de receitas utilizando ingredientes disponíveis.

### Fora do escopo inicial

Não implementar inicialmente:

- Rede social.
- Compartilhamento público de receitas.
- Comentários de outros usuários.
- Sistema de avaliação pública.
- Integração com supermercados.
- Aplicativo Android ou iOS nativo.
- Sincronização em nuvem com terceiros.
- Cálculo nutricional automático.

A arquitetura deverá permitir adicionar esses recursos futuramente, mas não deverá implementar funcionalidades fora do escopo sem autorização.

---

# 2. TECNOLOGIAS E ARQUITETURA

## 2.1. Backend

Utilizar:

- Python 3.12 ou superior.
- Flask.
- Flask-SQLAlchemy.
- Flask-Migrate ou Alembic para migrações.
- Flask-WTF ou validação equivalente para formulários e proteção CSRF.
- Pillow para processamento de imagens.
- Python-Markdown para interpretação de arquivos Markdown.
- Biblioteca padrão `json` para importação e exportação.

O Flask será responsável por:

- Processar requisições.
- Validar informações.
- Gerenciar o banco de dados.
- Processar uploads.
- Processar importações.
- Gerar exportações.
- Renderizar páginas HTML.
- Disponibilizar funcionalidades para o JavaScript por meio de endpoints internos.

## 2.2. Frontend

Utilizar:

- HTML5.
- CSS3.
- JavaScript puro (Vanilla JavaScript).
- Bootstrap 5.
- Bootstrap Icons.

Não utilizar React, Vue, Angular, Next.js ou outros frameworks JavaScript.

Não utilizar Node.js como requisito para execução da aplicação.

O frontend deverá ser renderizado preferencialmente com templates Jinja2 do Flask.

O JavaScript deverá ser utilizado para:

- Adicionar e remover ingredientes dinamicamente.
- Adicionar e remover passos.
- Reordenar ingredientes e passos.
- Gerenciar imagens.
- Controlar modais.
- Atualizar filtros.
- Realizar requisições AJAX/fetch quando necessário.
- Exibir notificações.
- Implementar interações da interface.

## 2.3. Banco de dados

Utilizar SQLite.

O banco deverá ser relacional, com chaves estrangeiras, índices e restrições adequadas.

Não armazenar imagens diretamente no banco de dados.

O banco armazenará os caminhos dos arquivos de imagem.

Ativar obrigatoriamente a integridade referencial do SQLite com `PRAGMA foreign_keys = ON` em todas as conexões.

## 2.4. Arquitetura da aplicação

Utilizar arquitetura modular, separando responsabilidades.

O projeto não deverá concentrar toda a aplicação em um único arquivo Python.

A organização sugerida é:

```text
receitas-app/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── recipe.py
│   │   ├── ingredient.py
│   │   ├── step.py
│   │   ├── tip.py
│   │   ├── category.py
│   │   ├── tag.py
│   │   ├── image.py
│   │   └── cooking_note.py
│   │
│   ├── routes/
│   │   ├── main.py
│   │   ├── recipes.py
│   │   ├── categories.py
│   │   ├── tags.py
│   │   ├── uploads.py
│   │   ├── imports.py
│   │   ├── exports.py
│   │   └── settings.py
│   │
│   ├── services/
│   │   ├── recipe_service.py
│   │   ├── search_service.py
│   │   ├── import_service.py
│   │   ├── export_service.py
│   │   ├── image_service.py
│   │   └── backup_service.py
│   │
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── recipes/
│   │   │   ├── list.html
│   │   │   ├── detail.html
│   │   │   ├── form.html
│   │   │   └── trash.html
│   │   ├── categories/
│   │   │   └── list.html
│   │   ├── tags/
│   │   │   └── list.html
│   │   ├── imports/
│   │   │   ├── upload.html
│   │   │   └── review.html
│   │   ├── settings/
│   │   │   └── index.html
│   │   └── errors/
│   │       ├── 404.html
│   │       └── 500.html
│   │
│   └── static/
│       ├── css/
│       │   ├── style.css
│       │   └── responsive.css
│       ├── js/
│       │   ├── main.js
│       │   ├── recipe-form.js
│       │   ├── search.js
│       │   ├── image-upload.js
│       │   └── import.js
│       └── images/
│           └── default-recipe.webp
│
├── instance/
│   ├── recipes.db
│   └── uploads/
│       ├── recipes/
│       └── steps/
│
├── backups/
│
├── migrations/
│
├── tests/
│   ├── test_recipes.py
│   ├── test_ingredients.py
│   ├── test_steps.py
│   ├── test_categories.py
│   ├── test_tags.py
│   ├── test_search.py
│   ├── test_import_export.py
│   ├── test_subrecipes.py
│   └── test_images.py
│
├── scripts/
│   ├── create_admin.py
│   └── backup.py
│
├── requirements.txt
├── run.py
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

A estrutura poderá ser adaptada tecnicamente, desde que a separação de responsabilidades seja mantida.

---

# 3. INTERFACE E NAVEGAÇÃO

## 3.1. Identidade visual

Desenvolver uma interface limpa, moderna e agradável, com inspiração em livros de receitas digitais.

Características:

- Fundo claro.
- Tons neutros.
- Destaques em verde suave ou outra cor discreta.
- Cards com cantos arredondados.
- Imagens com boa proporção.
- Tipografia de fácil leitura.
- Ícones consistentes.
- Espaçamento adequado.
- Botões de ações claramente identificados.

Evitar excesso de elementos visuais.

O sistema deverá priorizar a leitura e a utilização durante o preparo de receitas.

## 3.2. Menu principal

O menu deverá possuir:

1. Receitas.
2. Categorias.
3. Tags.
4. Favoritas.
5. Para fazer.
6. Adicionar receita.
7. Importar receitas.
8. Lixeira.
9. Configurações.

No desktop, utilizar menu lateral ou superior.

No celular, utilizar menu compacto ou navegação inferior, priorizando:

- Receitas.
- Pesquisa.
- Favoritas.
- Adicionar.

## 3.3. Página inicial

A página inicial deverá apresentar:

- Campo de pesquisa global.
- Botão para adicionar receita.
- Atalhos para categorias.
- Atalho para favoritas.
- Atalho para receitas não testadas.
- Receitas adicionadas recentemente.
- Receitas recentemente acessadas, caso seja implementado o registro de acesso.
- Quantidade total de receitas.

Não é necessário apresentar todos os dados simultaneamente. A interface deverá priorizar a pesquisa.

---

# 4. CADASTRO E ESTRUTURA DAS RECEITAS

## 4.1. Conceito de receita

Uma receita deverá ser composta pelas seguintes seções:

1. Informações gerais.
2. Ingredientes.
3. Modo de preparo.
4. Dicas adicionais.
5. Imagens.
6. Categoria.
7. Tags.
8. Origem.
9. Receitas relacionadas.

Cada seção deverá ser independente e editável.

## 4.2. Informações gerais

Campos:

| Campo | Tipo | Obrigatório |
|---|---|---|
| Título | Texto | Sim |
| Descrição | Texto longo | Não |
| Categoria | Relacionamento | Não |
| Rendimento | Texto | Não |
| Quantidade do rendimento | Número | Não |
| Unidade do rendimento | Texto | Não |
| Tempo de preparo | Inteiro (minutos) | Não |
| Tempo de cozimento | Inteiro (minutos) | Não |
| Tempo de descanso | Inteiro (minutos) | Não |
| Tempo total | Calculado ou informado | Não |
| Dificuldade | Enumeração | Não |
| Status | Enumeração | Sim |
| Favorita | Booleano | Sim |
| Data de criação | Automático | Sim |
| Data de atualização | Automático | Sim |
| Fonte | Texto | Não |
| URL de origem | URL | Não |
| Autor original | Texto | Não |

Dificuldade:

- Fácil.
- Médio.
- Difícil.

Status:

- Não testada.
- Testada.
- Aprovada.
- Em ajuste.

O status deverá ser editável independentemente do conteúdo da receita.

## 4.3. Ingredientes

Os ingredientes deverão ser armazenados individualmente.

Cada ingrediente deverá possuir:

| Campo | Tipo |
|---|---|
| ID | UUID ou identificador único |
| Receita | FK |
| Grupo | Texto opcional |
| Quantidade | Decimal opcional |
| Unidade | Texto |
| Nome | Texto obrigatório |
| Complemento | Texto opcional |
| Observação | Texto opcional |
| Ordem de exibição | Inteiro |

Exemplos:

| Quantidade | Unidade | Nome | Complemento |
|---|---|---|---|
| 100 | g | Cenoura | Descascada |
| 1 | unidade | Ovo | |
| 120 | ml | Óleo | |
| 2 | colher de sopa | Chocolate em pó | |

Regras:

- Quantidade deverá aceitar casas decimais.
- Quantidade poderá ficar vazia para expressões como "a gosto".
- Unidade deverá aceitar valores livres.
- Deverá existir uma lista de unidades sugeridas.
- Não restringir unidades a uma lista fechada.
- O nome do ingrediente deverá ser pesquisável.
- O complemento não deverá ser concatenado ao nome no banco.
- Permitir grupos de ingredientes.

Exemplos de grupos:

- Massa.
- Recheio.
- Cobertura.
- Calda.
- Finalização.

O grupo deverá ser um campo textual, não uma tabela obrigatória independente.

### Operações

O usuário deverá conseguir:

- Adicionar ingrediente.
- Editar ingrediente.
- Excluir ingrediente.
- Reordenar ingredientes.
- Alterar grupo.
- Duplicar ingrediente.
- Criar novo ingrediente sem sair do formulário.

A exclusão deverá solicitar confirmação quando aplicável.

## 4.4. Modo de preparo

Cada passo deverá ser um registro independente.

Campos:

| Campo | Tipo |
|---|---|
| ID | Identificador único |
| Receita | FK |
| Ordem | Inteiro |
| Título | Texto opcional |
| Instrução | Texto longo obrigatório |
| Tempo estimado | Inteiro opcional |
| Temperatura | Decimal opcional |
| Unidade da temperatura | Texto |
| Observação | Texto opcional |

Exemplo:

Passo 1 — Preparar a mistura líquida.

Bater a cenoura, o ovo, o açúcar e o óleo até obter uma mistura homogênea.

Passo 2 — Incorporar os ingredientes secos.

Adicionar farinha e fermento, misturando delicadamente.

Passo 3 — Assar.

Colocar em forma untada e levar ao forno preaquecido.

Regras:

- A numeração será automática.
- Permitir arrastar e soltar para alterar a ordem.
- Permitir adicionar imagens aos passos.
- Permitir excluir e editar individualmente.
- Permitir duplicar um passo.
- A numeração deverá ser recalculada após alterações.

## 4.5. Dicas adicionais

Cada dica será um registro independente.

Campos:

- ID.
- Receita.
- Tipo.
- Conteúdo.
- Ordem.

Tipos sugeridos:

- Dica.
- Substituição.
- Conservação.
- Congelamento.
- Erro a evitar.
- Variação.

O tipo não será obrigatório.

Deverá ser possível adicionar, editar, excluir e reorganizar dicas.

## 4.6. Imagens

Cada receita poderá possuir:

- Uma imagem principal.
- Várias imagens adicionais.
- Imagens vinculadas aos passos.

Formatos permitidos:

- JPG.
- JPEG.
- PNG.
- WEBP.

Regras:

1. Não armazenar imagens em Base64 no banco.
2. Armazenar os arquivos no diretório de uploads.
3. Salvar no banco apenas o caminho relativo.
4. Gerar nomes únicos para os arquivos.
5. Validar o conteúdo real do arquivo, não apenas a extensão.
6. Redimensionar imagens grandes.
7. Gerar miniaturas para listagens.
8. Preservar proporção da imagem.
9. Permitir escolher a imagem principal.
10. Permitir alterar ordem.
11. Permitir legenda.
12. Permitir exclusão independente.
13. Impedir exclusão física de arquivos que ainda estejam vinculados a registros ativos.

Limite inicial recomendado: 10 MB por imagem, configurável.

O sistema deverá utilizar Pillow para processar e otimizar as imagens.

O diretório deverá ser organizado de forma que seja possível identificar a qual receita pertence cada imagem.

---

# 5. RECEITAS PRINCIPAIS E SUBRECEITAS

## 5.1. Conceito

O sistema deverá permitir relacionar receitas por meio de uma estrutura hierárquica.

Exemplo:

Bolo de cenoura
- Bolo de cenoura fit.
- Bolo de cenoura individual.
- Bolo de cenoura de caneca.
- Bolo de cenoura sem lactose.

Cada subreceita deverá ser uma receita completa e independente.

Não implementar histórico de versões de receitas.

Não implementar versionamento automático.

Não criar snapshots a cada edição.

## 5.2. Estrutura de relacionamento

A tabela de receitas deverá possuir o campo:

`parent_recipe_id`

Regras:

- Se `parent_recipe_id` for NULL, a receita será principal ou independente.
- Se possuir um ID, será uma subreceita da receita indicada.
- Uma receita poderá possuir várias subreceitas.
- Uma subreceita poderá possuir outras subreceitas.
- Permitir hierarquia de múltiplos níveis.
- Não permitir que uma receita seja vinculada a si mesma.
- Não permitir ciclos de relacionamento.

Exemplo:

Bolo de cenoura
→ Bolo de cenoura fit
→ Bolo de cenoura fit de caneca.

## 5.3. Independência das subreceitas

Cada subreceita deverá possuir seus próprios:

- Ingredientes.
- Passos.
- Dicas.
- Imagens.
- Categoria.
- Tags.
- Rendimento.
- Tempo de preparo.
- Status.
- Fonte.

Alterar uma subreceita não deverá alterar a receita principal.

Alterar a receita principal não deverá alterar suas subreceitas.

Não utilizar herança automática de ingredientes, passos ou imagens.

Apenas o vínculo hierárquico deverá ser compartilhado.

## 5.4. Cadastro de subreceitas

Na tela de visualização de uma receita principal deverá existir o botão:

"Adicionar subreceita".

Ao clicar:

1. Abrir formulário de cadastro.
2. Preencher automaticamente `parent_recipe_id`.
3. Permitir cadastrar a receita normalmente.
4. Salvar como receita independente.
5. Exibir na seção de subreceitas da receita principal.

Também deverá ser possível criar uma subreceita a partir do formulário de cadastro, selecionando uma receita principal.

## 5.5. Duplicação de receitas

Implementar a funcionalidade "Duplicar receita".

Ao duplicar:

- Copiar informações gerais.
- Copiar ingredientes.
- Copiar passos.
- Copiar dicas.
- Copiar tags.
- Copiar categoria.
- Copiar imagens, utilizando cópias físicas independentes dos arquivos.
- Não copiar o status de exclusão.
- Não copiar histórico de acessos.
- Não copiar notas de testes anteriores.
- Não manter automaticamente o relacionamento com a receita original.

Após a duplicação, permitir escolher se será:

- Receita independente.
- Subreceita de outra receita.

A receita duplicada deverá receber um novo identificador.

## 5.6. Desvincular subreceita

Permitir transformar uma subreceita em receita independente.

Ao desvincular:

- Definir `parent_recipe_id = NULL`.
- Preservar todas as informações.
- Preservar imagens.
- Preservar ingredientes.
- Preservar passos.
- Não excluir registros.

## 5.7. Exclusão de receitas relacionadas

A exclusão deverá ser lógica.

Ao excluir uma receita que possua subreceitas:

- Exibir aviso informando a existência de subreceitas.
- Não excluir automaticamente as subreceitas.
- Permitir excluir somente a receita selecionada, mantendo as subreceitas como receitas independentes.
- Permitir, opcionalmente, mover as subreceitas para outra receita principal antes da exclusão.

Ao excluir permanentemente, verificar os relacionamentos e impedir perda acidental de dados.

## 5.8. Exibição

Na página de detalhes da receita, criar seção:

"Variações e subreceitas".

Exibir cards com:

- Imagem.
- Título.
- Categoria.
- Status.
- Tags principais.

Permitir navegar diretamente para cada subreceita.

---

# 6. CATEGORIAS

## 6.1. Objetivo

Permitir organizar receitas em categorias e subcategorias hierárquicas.

Exemplo:

- Doces
  - Bolos
  - Tortas
  - Sobremesas
  - Biscoitos
- Salgados
  - Lanches
  - Tortas salgadas
  - Massas
- Refeições
  - Almoço
  - Jantar
  - Acompanhamentos
- Bebidas
- Pães
- Molhos.

## 6.2. Modelo

Campos:

- ID.
- Nome.
- Descrição opcional.
- Parent ID.
- Ordem.
- Data de criação.

## 6.3. Funcionalidades

Permitir:

- Criar categoria.
- Criar subcategoria.
- Editar.
- Excluir.
- Reordenar.
- Visualizar quantidade de receitas.
- Mover receitas para outra categoria.

## 6.4. Regras

- Uma receita poderá possuir uma categoria principal.
- A categoria poderá ser opcional.
- Permitir múltiplos níveis de subcategorias.
- Impedir ciclos.
- Não permitir duplicatas de nomes dentro do mesmo nível de hierarquia.
- Ao excluir categoria utilizada, solicitar destino para as receitas.
- Nunca excluir receitas automaticamente ao excluir categoria.

A interface deverá apresentar as categorias em árvore.

---

# 7. TAGS

## 7.1. Objetivo

Permitir classificação flexível das receitas.

Exemplos:

- Fácil.
- Rápida.
- Econômica.
- Pequena porção.
- Air fryer.
- Forno.
- Micro-ondas.
- Congelável.
- Sem lactose.
- Sem glúten.

## 7.2. Modelo

Campos:

- ID.
- Nome.
- Descrição opcional.
- Cor opcional.
- Data de criação.

Relacionamento muitos-para-muitos entre receitas e tags.

## 7.3. Funcionalidades

- Criar tags.
- Editar.
- Excluir.
- Selecionar múltiplas tags.
- Criar tags durante o cadastro da receita.
- Pesquisar tags.
- Filtrar receitas por tags.
- Exibir quantidade de receitas vinculadas.

## 7.4. Regras

- Evitar tags duplicadas.
- Comparar nomes ignorando maiúsculas e minúsculas.
- Remover espaços excedentes.
- Permitir várias tags por receita.
- Excluir tag não deverá excluir receitas.
- Permitir filtrar por várias tags simultaneamente.

A aplicação deverá oferecer dois modos de combinação:

- Todas as tags selecionadas (AND).
- Qualquer uma das tags selecionadas (OR).

---

# 8. PESQUISA E FILTROS

Esta é uma das funcionalidades mais importantes da aplicação.

A pesquisa deverá ser implementada de maneira que encontre receitas mesmo quando o termo pesquisado não estiver no título.

## 8.1. Campos pesquisáveis

Pesquisar nos seguintes campos:

1. Título.
2. Descrição.
3. Ingredientes.
4. Complementos dos ingredientes.
5. Tags.
6. Categorias.
7. Dicas.
8. Instruções dos passos.

## 8.2. Comportamento

Exemplos:

Pesquisa: `cenoura`

Deverá encontrar:

- Bolo de cenoura.
- Bolo fit com cenoura.
- Receitas que contenham cenoura como ingrediente.

Pesquisa: `chocolate cenoura`

Deverá permitir encontrar receitas que contenham os dois termos, mesmo que estejam em campos diferentes.

Pesquisa: `air fryer`

Deverá encontrar receitas que possuam essa tag ou expressão em outro campo pesquisável.

## 8.3. Requisitos da pesquisa

- Ignorar diferença entre maiúsculas e minúsculas.
- Ignorar acentos.
- Permitir correspondência parcial.
- Aceitar múltiplas palavras.
- Permitir combinar pesquisa com filtros.
- Permitir limpar filtros.
- Exibir quantidade de resultados.
- Exibir mensagem amigável quando não houver resultados.

Utilizar funções de normalização textual e índices adequados no SQLite.

Para uma primeira versão, implementar pesquisa com SQL `LIKE` e campos normalizados, ou mecanismo FTS5 quando disponível.

A escolha deverá garantir que a pesquisa por ingredientes e palavras de diferentes campos funcione corretamente.

Não utilizar serviços externos de pesquisa.

## 8.4. Pesquisa por ingredientes

Implementar um filtro específico para ingredientes.

O usuário poderá inserir vários ingredientes.

Exemplo:

- Frango.
- Batata.
- Creme de leite.

Disponibilizar:

- Encontrar receitas que contenham todos os ingredientes.
- Encontrar receitas que contenham pelo menos um ingrediente.

A busca deverá considerar os nomes dos ingredientes e permitir correspondência parcial.

## 8.5. Filtros

Disponibilizar:

- Categoria.
- Subcategoria.
- Tags.
- Status.
- Favoritas.
- Tempo de preparo.
- Dificuldade.
- Tipo de receita (principal ou subreceita).
- Ingredientes.

Permitir combinar vários filtros simultaneamente.

## 8.6. Ordenação

Disponibilizar:

- Nome A–Z.
- Nome Z–A.
- Mais recentes.
- Mais antigas.
- Última atualização.
- Menor tempo de preparo.
- Maior tempo de preparo.
- Favoritas primeiro.

## 8.7. Paginação

Não carregar toda a biblioteca de uma vez.

Implementar paginação ou carregamento incremental.

A quantidade por página deverá ser configurável, com padrão inicial de 20 receitas.

---

# 9. BIBLIOTECA DE RECEITAS

## 9.1. Exibição

A biblioteca deverá permitir dois modos:

- Grade de cards.
- Lista compacta.

## 9.2. Cards

Cada card deverá apresentar:

- Imagem de capa.
- Título.
- Categoria.
- Tags principais.
- Tempo total, se informado.
- Indicador de favorita.
- Indicador de subreceitas, quando aplicável.

Não exibir todos os dados da receita no card.

## 9.3. Ações rápidas

Permitir:

- Abrir.
- Editar.
- Duplicar.
- Favoritar/desfavoritar.
- Excluir.

## 9.4. Receitas sem imagem

Utilizar imagem padrão local.

Não depender de imagens externas para preencher cards.

## 9.5. Página de detalhes

Organização sugerida:

1. Imagem de capa.
2. Título.
3. Descrição.
4. Categoria e tags.
5. Informações de preparo e rendimento.
6. Ingredientes.
7. Modo de preparo.
8. Dicas.
9. Galeria.
10. Fonte.
11. Variações e subreceitas.
12. Notas pessoais, caso implementadas.

A página deverá possuir ações:

- Editar.
- Duplicar.
- Favoritar.
- Excluir.
- Imprimir/exportar PDF futuramente.
- Adicionar subreceita.

---

# 10. FORMULÁRIO DE CADASTRO E EDIÇÃO

## 10.1. Estrutura

Organizar o formulário em seções:

1. Informações principais.
2. Categoria e tags.
3. Ingredientes.
4. Modo de preparo.
5. Dicas.
6. Imagens.
7. Fonte.
8. Relacionamento com outras receitas.

O formulário poderá utilizar abas ou seções expansíveis.

Evitar uma página excessivamente longa no celular.

## 10.2. Ingredientes dinâmicos

A interface deverá permitir adicionar ingredientes sem recarregar a página.

Cada linha deverá possuir:

- Quantidade.
- Unidade.
- Nome.
- Complemento.
- Grupo.
- Botão editar/excluir.
- Controle de ordenação.

Implementar botão "Adicionar ingrediente".

## 10.3. Passos dinâmicos

Cada passo deverá possuir:

- Título.
- Instrução.
- Tempo.
- Temperatura.
- Imagem opcional.
- Botão excluir.
- Controle de ordenação.

Implementar botão "Adicionar passo".

## 10.4. Dicas dinâmicas

Permitir adicionar múltiplas dicas.

Cada dica deverá possuir:

- Tipo.
- Texto.
- Ordem.
- Exclusão.

## 10.5. Salvamento

O formulário deverá possuir:

- Botão Salvar.
- Botão Cancelar.
- Botão Salvar como rascunho, quando aplicável.

Não exigir que todos os campos opcionais estejam preenchidos.

Título será obrigatório.

A receita poderá ser salva sem ingredientes, passos, dicas ou imagens.

Exibir mensagens de validação próximas aos campos.

Antes de sair de um formulário com alterações não salvas, exibir aviso de confirmação.

Não criar automaticamente um histórico de versões.

---

# 11. IMPORTAÇÃO DE RECEITAS

## 11.1. Objetivo

Permitir cadastrar receitas por meio de arquivos, além do formulário manual.

A importação deverá ser preparada para receber diferentes formatos.

## 11.2. Formatos da primeira versão

Obrigatórios:

- JSON.
- Markdown (.md).
- Texto simples colado em formulário.

Futuros:

- PDF.
- DOCX.
- TXT com interpretação assistida.
- Imagens.
- URLs.

## 11.3. Formato JSON

JSON será o formato oficial de intercâmbio de receitas.

Deverá conter:

- Versão do esquema.
- Informações gerais.
- Ingredientes.
- Passos.
- Dicas.
- Tags.
- Categoria.
- Imagens.
- Fonte.
- Subreceitas, quando exportadas em conjunto.

Utilizar o seguinte padrão como base:

```json
{
  "schema_version": "1.0",
  "title": "Bolo de cenoura pequeno",
  "description": "Bolo caseiro com cobertura de chocolate",
  "category": "Bolos",
  "tags": [
    "caseiro",
    "pequeno"
  ],
  "favorite": true,
  "status": "nao_testada",
  "yield": {
    "quantity": 1,
    "unit": "bolo pequeno"
  },
  "times": {
    "prep_minutes": 15,
    "cook_minutes": 35,
    "rest_minutes": 0
  },
  "difficulty": "facil",
  "ingredients": [
    {
      "group": "Massa",
      "quantity": 100,
      "unit": "g",
      "name": "cenoura",
      "notes": "descascada"
    },
    {
      "group": "Massa",
      "quantity": 1,
      "unit": "unidade",
      "name": "ovo",
      "notes": ""
    },
    {
      "group": "Massa",
      "quantity": 100,
      "unit": "g",
      "name": "açúcar",
      "notes": ""
    }
  ],
  "steps": [
    {
      "order": 1,
      "title": "Bater os ingredientes líquidos",
      "text": "Bata a cenoura, o ovo e o óleo.",
      "duration_minutes": null,
      "temperature": null,
      "temperature_unit": "C"
    }
  ],
  "tips": [
    {
      "type": "tip",
      "text": "Não misture excessivamente a farinha."
    }
  ],
  "images": [],
  "source": {
    "type": "personal",
    "url": null,
    "author": null
  },
  "subrecipes": []
}
```

Esse exemplo será o contrato inicial do importador.

O importador deverá aceitar campos opcionais ausentes e aplicar valores padrão apropriados.

Não deverá descartar silenciosamente campos desconhecidos: apresentar aviso na revisão para que o usuário saiba que alguma informação não foi interpretada.

## 11.4. Importação de JSON

Fluxo obrigatório:

1. Selecionar arquivo.
2. Validar extensão e tamanho.
3. Ler conteúdo.
4. Validar sintaxe JSON.
5. Validar estrutura.
6. Identificar campos reconhecidos.
7. Interpretar ingredientes, passos e dicas.
8. Mostrar tela de revisão.
9. Permitir edição.
10. Confirmar importação.
11. Salvar no banco.
12. Apresentar resultado.

Não salvar automaticamente antes da confirmação.

## 11.5. Importação de Markdown

Utilizar um padrão definido.

Exemplo:

```markdown
# Bolo de cenoura pequeno

## Descrição
Bolo caseiro com cobertura de chocolate.

## Categoria
Bolos

## Tags
caseiro, pequeno, lanche

## Rendimento
1 bolo pequeno

## Tempo de preparo
15 minutos

## Tempo de forno
35 minutos

## Ingredientes

### Massa
- 100 g de cenoura descascada
- 1 ovo
- 100 g de açúcar
- 120 ml de óleo
- 100 g de farinha
- 5 g de fermento

### Cobertura
- 2 colheres de sopa de chocolate em pó
- 120 ml de leite

## Modo de preparo

### 1. Preparar a massa
Bata a cenoura, o ovo, o açúcar e o óleo.

### 2. Incorporar os secos
Adicione a farinha e o fermento.

### 3. Assar
Leve ao forno preaquecido.

## Dicas

- Não misturar excessivamente a massa.
- Fazer o teste do palito.

## Fonte
Receita pessoal.
```

O interpretador deverá:

- Reconhecer os títulos.
- Reconhecer ingredientes em listas.
- Reconhecer grupos de ingredientes.
- Reconhecer passos numerados.
- Reconhecer dicas.
- Identificar metadados.
- Apresentar tela de revisão.

Se não conseguir interpretar um trecho, deverá preservar o texto original em uma área de conteúdo não classificado para que o usuário possa corrigir.

## 11.6. Importação por texto

Disponibilizar uma área de texto para colar uma receita.

O sistema deverá tentar identificar:

- Título.
- Ingredientes.
- Modo de preparo.
- Dicas.
- Rendimento.
- Tempo.

Na primeira versão, implementar interpretação por padrões e estrutura de texto.

Não exigir API de IA.

Se a interpretação for incompleta, permitir classificação manual dos trechos na tela de revisão.

## 11.7. Duplicidade

Antes de importar, verificar possíveis duplicatas por título normalizado.

Se existir uma receita com título semelhante, apresentar aviso.

Não bloquear a importação automaticamente.

Permitir:

- Importar como nova receita.
- Cancelar.
- Revisar a receita existente.

Nunca sobrescrever uma receita sem confirmação explícita.

---

# 12. EXPORTAÇÃO

## 12.1. Exportar receita individual

Permitir exportar uma receita em:

- JSON.
- Markdown.

O arquivo JSON deverá manter toda a estrutura da receita.

As imagens deverão poder ser incluídas em um pacote ZIP, com caminhos relativos e arquivos físicos.

## 12.2. Exportar biblioteca completa

Permitir exportar toda a biblioteca.

Formato recomendado:

```text
backup-receitas-2026-11-27.zip
│
├── database.json
├── categories.json
├── tags.json
├── manifest.json
│
└── images/
    ├── recipes/
    └── steps/
```

O arquivo deverá conter:

- Receitas.
- Ingredientes.
- Passos.
- Dicas.
- Categorias.
- Tags.
- Relacionamentos.
- Subreceitas.
- Imagens.
- Metadados necessários à restauração.

## 12.3. Restauração

Implementar função de restauração a partir do pacote exportado.

A restauração deverá:

1. Validar o arquivo.
2. Validar a estrutura.
3. Verificar integridade.
4. Apresentar resumo do conteúdo.
5. Pedir confirmação.
6. Restaurar dados e imagens.
7. Preservar relacionamentos.
8. Apresentar resultado.

A restauração completa deverá ser transacional sempre que possível.

Criar backup de segurança antes de substituir dados existentes.

---

# 13. LIXEIRA E EXCLUSÃO

## 13.1. Exclusão lógica

A exclusão de receitas deverá utilizar o campo `deleted_at`.

Quando uma receita for excluída:

- Não remover imediatamente do banco.
- Preencher `deleted_at`.
- Ocultar da biblioteca normal.
- Preservar ingredientes.
- Preservar passos.
- Preservar dicas.
- Preservar imagens.
- Preservar tags e categorias.
- Permitir recuperação.

## 13.2. Lixeira

Criar página própria.

Exibir:

- Nome.
- Imagem.
- Data de exclusão.
- Ação Restaurar.
- Ação Excluir permanentemente.

## 13.3. Exclusão permanente

Exigir confirmação.

Antes de excluir, verificar se existem subreceitas ou outros relacionamentos.

Não permitir que a exclusão de uma categoria ou tag exclua receitas.

Arquivos de imagem deverão ser removidos somente quando não forem mais utilizados por nenhum registro.

---

# 14. MODELO DE DADOS SQLITE

Implementar o seguinte modelo lógico.

## 14.1. Tabela recipes

| Campo | Tipo SQLite | Observação |
|---|---|---|
| id | TEXT | UUID, PK |
| parent_recipe_id | TEXT | FK para recipes.id, NULL permitido |
| title | TEXT | Obrigatório |
| description | TEXT | Opcional |
| category_id | INTEGER | FK categories.id |
| yield_quantity | REAL | Opcional |
| yield_unit | TEXT | Opcional |
| prep_minutes | INTEGER | Opcional |
| cook_minutes | INTEGER | Opcional |
| rest_minutes | INTEGER | Opcional |
| difficulty | TEXT | Opcional |
| status | TEXT | Padrão nao_testada |
| favorite | BOOLEAN | Padrão false |
| source_type | TEXT | Opcional |
| source_url | TEXT | Opcional |
| source_author | TEXT | Opcional |
| created_at | DATETIME | Obrigatório |
| updated_at | DATETIME | Obrigatório |
| deleted_at | DATETIME | NULL enquanto ativa |

Não criar campos de versionamento.

## 14.2. Tabela ingredients

| Campo | Tipo |
|---|---|
| id | INTEGER PK |
| recipe_id | TEXT FK |
| group_name | TEXT |
| quantity | REAL |
| unit | TEXT |
| name | TEXT |
| normalized_name | TEXT |
| notes | TEXT |
| sort_order | INTEGER |

## 14.3. Tabela steps

| Campo | Tipo |
|---|---|
| id | INTEGER PK |
| recipe_id | TEXT FK |
| title | TEXT |
| instructions | TEXT |
| duration_minutes | INTEGER |
| temperature | REAL |
| temperature_unit | TEXT |
| notes | TEXT |
| sort_order | INTEGER |

## 14.4. Tabela tips

| Campo | Tipo |
|---|---|
| id | INTEGER PK |
| recipe_id | TEXT FK |
| type | TEXT |
| content | TEXT |
| sort_order | INTEGER |

## 14.5. Tabela categories

| Campo | Tipo |
|---|---|
| id | INTEGER PK |
| parent_id | INTEGER FK |
| name | TEXT |
| description | TEXT |
| sort_order | INTEGER |
| created_at | DATETIME |

## 14.6. Tabela tags

| Campo | Tipo |
|---|---|
| id | INTEGER PK |
| name | TEXT |
| normalized_name | TEXT UNIQUE |
| color | TEXT |
| created_at | DATETIME |

## 14.7. Tabela recipe_tags

| Campo | Tipo |
|---|---|
| recipe_id | TEXT FK |
| tag_id | INTEGER FK |

Chave primária composta: recipe_id + tag_id.

## 14.8. Tabela recipe_images

| Campo | Tipo |
|---|---|
| id | INTEGER PK |
| recipe_id | TEXT FK |
| file_path | TEXT |
| caption | TEXT |
| is_cover | BOOLEAN |
| sort_order | INTEGER |
| created_at | DATETIME |

## 14.9. Tabela step_images

| Campo | Tipo |
|---|---|
| id | INTEGER PK |
| step_id | INTEGER FK |
| file_path | TEXT |
| caption | TEXT |
| sort_order | INTEGER |

## 14.10. Tabela cooking_notes

Opcional, mas recomendada para a primeira estrutura de banco.

| Campo | Tipo |
|---|---|
| id | INTEGER PK |
| recipe_id | TEXT FK |
| title | TEXT |
| content | TEXT |
| test_date | DATE |
| created_at | DATETIME |

Notas de preparo não devem alterar automaticamente a receita.

## 14.11. Integridade e relacionamentos

Definir corretamente:

- Chaves estrangeiras.
- Índices.
- Restrições de unicidade.
- Exclusões em cascata para elementos internos da receita, quando houver exclusão permanente.
- Proteção de relacionamentos de receitas principais e subreceitas.
- Transações nas operações que alteram múltiplas tabelas.

A exclusão lógica não deverá acionar exclusões em cascata.

Não permitir ciclos em categorias nem em receitas relacionadas.

---

# 15. ROTAS E ENDPOINTS

Implementar rotas REST internas, organizadas por Blueprint.

## 15.1. Receitas

| Método | Endpoint | Função |
|---|---|---|
| GET | / | Página inicial |
| GET | /recipes | Biblioteca |
| GET | /recipes/new | Formulário |
| POST | /recipes/new | Criar receita |
| GET | /recipes/<id> | Visualizar |
| GET | /recipes/<id>/edit | Editar |
| POST | /recipes/<id>/edit | Salvar alterações |
| POST | /recipes/<id>/delete | Excluir |
| POST | /recipes/<id>/restore | Restaurar |
| POST | /recipes/<id>/duplicate | Duplicar |
| GET | /recipes/<id>/subrecipes | Listar subreceitas |
| POST | /recipes/<id>/subrecipes | Criar subreceita |
| POST | /recipes/<id>/unlink | Desvincular subreceita |
| POST | /recipes/<id>/favorite | Alternar favorita |

## 15.2. Ingredientes

| Método | Endpoint | Função |
|---|---|---|
| POST | /api/recipes/<id>/ingredients | Adicionar |
| PUT | /api/ingredients/<id> | Editar |
| DELETE | /api/ingredients/<id> | Excluir |
| POST | /api/recipes/<id>/ingredients/reorder | Reordenar |

## 15.3. Passos

| Método | Endpoint | Função |
|---|---|---|
| POST | /api/recipes/<id>/steps | Adicionar |
| PUT | /api/steps/<id> | Editar |
| DELETE | /api/steps/<id> | Excluir |
| POST | /api/recipes/<id>/steps/reorder | Reordenar |

## 15.4. Categorias

| Método | Endpoint | Função |
|---|---|---|
| GET | /categories | Listar |
| POST | /categories | Criar |
| PUT | /categories/<id> | Editar |
| DELETE | /categories/<id> | Excluir |

## 15.5. Tags

| Método | Endpoint | Função |
|---|---|---|
| GET | /tags | Listar |
| POST | /tags | Criar |
| PUT | /tags/<id> | Editar |
| DELETE | /tags/<id> | Excluir |

## 15.6. Importação e exportação

| Método | Endpoint | Função |
|---|---|---|
| GET | /import | Página de importação |
| POST | /import/json | Interpretar JSON |
| POST | /import/markdown | Interpretar Markdown |
| POST | /import/text | Interpretar texto |
| POST | /import/confirm | Confirmar importação |
| GET | /export/recipe/<id>/json | Exportar JSON |
| GET | /export/recipe/<id>/markdown | Exportar Markdown |
| GET | /export/all | Exportar biblioteca |

## 15.7. Pesquisa

GET `/api/search`

Parâmetros:

- q.
- category_id.
- tag_ids.
- status.
- favorite.
- ingredient_mode.
- ingredients.
- difficulty.
- max_prep_minutes.
- page.
- per_page.
- sort.

A pesquisa deverá retornar dados suficientes para renderizar os cards, sem carregar todos os detalhes de cada receita.

---

# 16. RESPONSIVIDADE E EXPERIÊNCIA MOBILE

A interface deverá ser desenvolvida com abordagem mobile-first.

## 16.1. Desktop

- Menu lateral.
- Biblioteca em grade.
- Formulário com melhor aproveitamento horizontal.
- Cards em múltiplas colunas.
- Detalhes com imagens e conteúdo bem distribuídos.

## 16.2. Mobile

- Menu compacto.
- Cards em uma ou duas colunas, conforme largura.
- Formulários em coluna única.
- Botões com área de toque adequada.
- Ingredientes em listas simples.
- Passos em cards.
- Imagens adaptáveis.
- Pesquisa facilmente acessível.
- Evitar tabelas com rolagem horizontal.

## 16.3. Modo cozinha

Preparar a estrutura para um futuro modo cozinha.

Características desejadas:

- Texto maior.
- Ingredientes com checklist.
- Passos individualizados.
- Navegação entre etapas.
- Imagens maiores.
- Interface sem distrações.

Na primeira versão, implementar ao menos o checklist de ingredientes na visualização.

O estado de checklist não deverá alterar os dados permanentes da receita.

---

# 17. SEGURANÇA E PROTEÇÃO DOS DADOS

Mesmo sendo uma aplicação pessoal, implementar medidas básicas de segurança.

## 17.1. Acesso

Preparar autenticação por login e senha.

Se a aplicação for utilizada somente em rede doméstica, não disponibilizar publicamente sem autenticação.

Armazenar senhas utilizando hash seguro, nunca em texto puro.

Utilizar variáveis de ambiente para segredos.

## 17.2. Formulários

- Proteção CSRF.
- Validação no backend.
- Escape de conteúdo HTML.
- Proteção contra XSS.
- Consultas parametrizadas.
- Validação de identificadores.
- Mensagens de erro sem exposição de detalhes internos.

## 17.3. Upload

- Validar extensão.
- Validar MIME.
- Validar conteúdo real.
- Limitar tamanho.
- Gerar nomes únicos.
- Não executar arquivos enviados.
- Não permitir caminhos arbitrários.

## 17.4. SQLite

- Utilizar transações.
- Ativar foreign keys.
- Implementar backup consistente.
- Não copiar o arquivo do banco enquanto houver operações de escrita sem garantir consistência.
- Utilizar a API de backup do SQLite ou mecanismo equivalente.

---

# 18. BACKUP E MANUTENÇÃO

## 18.1. Backup automático

Criar funcionalidade de backup automático.

O backup deverá incluir:

- Banco SQLite.
- Diretório de imagens.
- Arquivos necessários para restauração.

Configurações iniciais:

- Backup diário.
- Manter os últimos 30 backups.
- Permitir backup manual.
- Permitir download do backup.
- Permitir restaurar backup.

O número de backups e a frequência deverão ser configuráveis.

## 18.2. Consistência

O backup do banco e das imagens deverá representar um estado consistente.

Utilizar transação ou mecanismo de backup apropriado.

Não considerar backup completo se apenas o banco estiver salvo e as imagens não.

## 18.3. Logs

Registrar:

- Erros de aplicação.
- Erros de importação.
- Erros de backup.
- Problemas de upload.
- Operações administrativas relevantes.

Não registrar senhas ou dados sensíveis.

---

# 19. INSTALAÇÃO E EXECUÇÃO

## 19.1. Execução local

A aplicação deverá poder ser executada em Linux, Windows ou macOS com Python instalado.

Comandos previstos:

```bash
python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

python run.py
```

No Windows, documentar o comando equivalente para ativar o ambiente virtual.

## 19.2. Docker

Preparar Dockerfile e docker-compose.yml.

O container deverá:

- Executar a aplicação.
- Preservar o banco em volume persistente.
- Preservar imagens em volume persistente.
- Preservar backups.
- Permitir configuração de porta.
- Permitir configuração de segredo e credenciais.

Não armazenar dados importantes somente dentro do container.

## 19.3. Configuração

Disponibilizar `.env.example` com:

- SECRET_KEY.
- DATABASE_PATH.
- UPLOAD_FOLDER.
- BACKUP_FOLDER.
- MAX_UPLOAD_SIZE.
- APP_PORT.
- APP_HOST.
- BACKUP_RETENTION_DAYS.

Não colocar senhas reais ou segredos no repositório.

---

# 20. TESTES E CRITÉRIOS DE ACEITAÇÃO

A implementação só será considerada concluída quando os testes abaixo forem atendidos.

## 20.1. Cadastro

- [ ] Criar receita com apenas título.
- [ ] Criar receita completa.
- [ ] Adicionar vários ingredientes.
- [ ] Adicionar grupos de ingredientes.
- [ ] Adicionar vários passos.
- [ ] Adicionar dicas.
- [ ] Adicionar imagens.
- [ ] Criar receita sem imagem.
- [ ] Editar individualmente todos os elementos.
- [ ] Reordenar ingredientes.
- [ ] Reordenar passos.
- [ ] Reordenar dicas.

## 20.2. Subreceitas

- [ ] Criar receita principal.
- [ ] Criar várias subreceitas.
- [ ] Criar subreceita de outra subreceita.
- [ ] Editar subreceita sem alterar a principal.
- [ ] Editar principal sem alterar subreceitas.
- [ ] Duplicar receita.
- [ ] Desvincular subreceita.
- [ ] Impedir relacionamento circular.
- [ ] Excluir principal sem excluir automaticamente subreceitas.

## 20.3. Categorias e tags

- [ ] Criar categorias.
- [ ] Criar subcategorias.
- [ ] Editar categorias.
- [ ] Excluir categorias utilizadas mediante tratamento dos vínculos.
- [ ] Criar tags.
- [ ] Evitar duplicatas.
- [ ] Associar múltiplas tags.
- [ ] Filtrar por categorias e tags.

## 20.4. Pesquisa

- [ ] Encontrar pelo título.
- [ ] Encontrar por ingrediente.
- [ ] Encontrar por tag.
- [ ] Encontrar por categoria.
- [ ] Encontrar por dica.
- [ ] Encontrar por palavras em campos diferentes.
- [ ] Pesquisar sem diferenciar maiúsculas e minúsculas.
- [ ] Pesquisar sem diferenciar acentos.
- [ ] Filtrar por múltiplos ingredientes.
- [ ] Combinar pesquisa e filtros.
- [ ] Paginar resultados.

## 20.5. Importação

- [ ] Importar JSON válido.
- [ ] Recusar JSON inválido.
- [ ] Importar Markdown.
- [ ] Importar texto.
- [ ] Exibir tela de revisão.
- [ ] Permitir corrigir campos.
- [ ] Preservar trechos não interpretados.
- [ ] Avisar sobre possíveis duplicatas.
- [ ] Não salvar antes da confirmação.

## 20.6. Exportação

- [ ] Exportar JSON individual.
- [ ] Exportar Markdown individual.
- [ ] Exportar imagens.
- [ ] Exportar biblioteca completa.
- [ ] Restaurar biblioteca completa.
- [ ] Preservar relacionamento de subreceitas após restauração.

## 20.7. Exclusão

- [ ] Excluir receita logicamente.
- [ ] Restaurar receita.
- [ ] Excluir permanentemente.
- [ ] Exibir confirmação.
- [ ] Não perder imagens de receitas ainda existentes.
- [ ] Tratar corretamente subreceitas.

## 20.8. Interface

- [ ] Funcionar em desktop.
- [ ] Funcionar em tablet.
- [ ] Funcionar em celular.
- [ ] Não apresentar rolagem horizontal indevida.
- [ ] Formulários funcionais em telas pequenas.
- [ ] Imagens adaptáveis.
- [ ] Navegação funcional.
- [ ] Mensagens de erro e sucesso.
- [ ] Estados vazios bem apresentados.

## 20.9. Segurança

- [ ] Senhas armazenadas com hash.
- [ ] CSRF habilitado.
- [ ] Validação backend.
- [ ] Upload validado.
- [ ] SQL parametrizado.
- [ ] Segredos fora do código.
- [ ] Backup consistente.

---

# 21. ORDEM DE IMPLEMENTAÇÃO

A IA deverá implementar o sistema por etapas, sem tentar desenvolver tudo simultaneamente.

Cada etapa deverá ser funcional e testada antes de avançar.

## Etapa 1 — Estrutura inicial

- Criar projeto Python.
- Configurar Flask.
- Configurar SQLAlchemy.
- Configurar SQLite.
- Criar modelos.
- Configurar migrações.
- Criar estrutura de templates.
- Criar layout base.
- Configurar Bootstrap.
- Implementar execução local.

**Critério de conclusão:** aplicação inicia sem erros e consegue conectar ao banco.

## Etapa 2 — Cadastro de receitas

- Criar formulário.
- Implementar informações gerais.
- Implementar ingredientes dinâmicos.
- Implementar passos dinâmicos.
- Implementar dicas.
- Implementar salvamento.
- Implementar edição.

**Critério de conclusão:** cadastrar, visualizar e editar uma receita completa.

## Etapa 3 — Categorias e tags

- Criar gerenciamento de categorias.
- Implementar subcategorias.
- Criar gerenciamento de tags.
- Implementar associação com receitas.

**Critério de conclusão:** organizar receitas por categorias e tags.

## Etapa 4 — Subreceitas

- Implementar parent_recipe_id.
- Criar subreceitas.
- Exibir hierarquia.
- Implementar duplicação.
- Implementar desvinculação.
- Implementar regras de exclusão.

**Critério de conclusão:** hierarquia de receitas funcionando sem compartilhamento indevido de dados.

## Etapa 5 — Imagens

- Implementar upload.
- Implementar compressão.
- Criar galeria.
- Criar capa.
- Implementar imagens dos passos.
- Implementar exclusão segura.

**Critério de conclusão:** imagens persistem após reinicialização da aplicação.

## Etapa 6 — Biblioteca e pesquisa

- Criar página inicial.
- Criar cards.
- Implementar pesquisa global.
- Implementar pesquisa por ingredientes.
- Implementar filtros.
- Implementar ordenação.
- Implementar paginação.

**Critério de conclusão:** localizar receitas por todos os campos especificados.

## Etapa 7 — Importação e exportação

- Implementar JSON.
- Implementar Markdown.
- Implementar texto.
- Implementar tela de revisão.
- Implementar exportação.
- Implementar pacote de backup.

**Critério de conclusão:** importar e exportar receitas sem perder dados ou relacionamentos.

## Etapa 8 — Lixeira e segurança

- Implementar exclusão lógica.
- Implementar recuperação.
- Implementar exclusão permanente.
- Implementar autenticação.
- Implementar proteção CSRF.
- Implementar validações.

**Critério de conclusão:** dados protegidos contra exclusões acidentais e acessos indevidos.

## Etapa 9 — Responsividade e acabamento

- Revisar desktop.
- Revisar tablet.
- Revisar celular.
- Melhorar formulários.
- Melhorar navegação.
- Melhorar mensagens.
- Corrigir problemas visuais.

**Critério de conclusão:** aplicação confortável e funcional em todos os tamanhos de tela.

## Etapa 10 — Backup e documentação

- Implementar backup automático.
- Implementar restauração.
- Documentar instalação.
- Documentar configuração.
- Documentar estrutura.
- Documentar operação.

**Critério de conclusão:** aplicação instalável e restaurável sem depender da IA que a desenvolveu.

---

# 22. INSTRUÇÕES OBRIGATÓRIAS PARA A IA DESENVOLVEDORA

Estas instruções deverão ser respeitadas durante todo o desenvolvimento.

## 22.1. Não simplificar os requisitos

Não remover funcionalidades descritas neste documento por considerar que são desnecessárias.

Se uma funcionalidade for complexa, implementá-la na etapa correspondente, sem eliminá-la.

## 22.2. Não entregar apenas protótipos

Todos os botões deverão executar suas funções reais.

Não criar botões decorativos.

Não utilizar dados fictícios como se fossem dados reais.

Não deixar formulários sem persistência.

Não simular operações de banco de dados.

## 22.3. Persistência real

Todas as operações deverão funcionar com o SQLite.

Após reiniciar a aplicação, as receitas, categorias, tags, imagens e relacionamentos deverão continuar disponíveis.

## 22.4. Independência dos dados

Não compartilhar ingredientes, passos, dicas ou imagens entre receitas.

Subreceitas deverão possuir dados próprios.

## 22.5. Não implementar histórico de edições

Não criar tabelas de versões.

Não criar snapshots de cada alteração.

Não criar mecanismo de restauração de edições individuais.

O sistema deverá possuir somente receitas e seus relacionamentos.

## 22.6. Evitar código excessivamente complexo

Preferir soluções simples, legíveis e documentadas.

Não introduzir tecnologias desnecessárias.

Não adicionar dependências sem necessidade.

Não criar arquitetura distribuída.

Não exigir serviços externos.

## 22.7. Tratamento de erros

Toda operação deverá tratar erros.

Exibir mensagens compreensíveis ao usuário.

Registrar detalhes técnicos nos logs.

Não apresentar stack traces na interface.

## 22.8. Não interromper o desenvolvimento com dúvidas desnecessárias

Quando houver uma decisão técnica não especificada, adotar a solução mais simples e coerente com os requisitos.

Registrar a decisão no README.

Não alterar os requisitos funcionais sem autorização.

## 22.9. Implementação incremental

Antes de iniciar uma nova etapa:

1. Verificar o código existente.
2. Verificar funcionalidades já implementadas.
3. Identificar dependências.
4. Não sobrescrever funcionalidades prontas sem necessidade.
5. Implementar a etapa atual.
6. Executar os testes.
7. Corrigir erros.
8. Atualizar documentação.
9. Informar o que foi concluído e o que permanece pendente.

## 22.10. Critério de conclusão

O projeto somente poderá ser considerado concluído quando:

- Todas as funcionalidades obrigatórias estiverem implementadas.
- Todos os testes obrigatórios estiverem passando.
- A aplicação estiver persistindo os dados corretamente.
- A interface estiver responsiva.
- Importação e exportação estiverem funcionando.
- O backup puder ser restaurado.
- Não houver botões ou funcionalidades simuladas.
- A documentação de instalação estiver atualizada.

---

# 23. RESULTADO ESPERADO

Ao final do desenvolvimento, deverá existir uma aplicação web pessoal que permita:

1. Armazenar todas as receitas em uma biblioteca organizada.
2. Cadastrar receitas manualmente ou importar arquivos.
3. Pesquisar por título, ingredientes, tags, categorias e conteúdo.
4. Visualizar receitas de forma confortável.
5. Editar ingredientes, passos e dicas individualmente.
6. Organizar receitas por categorias e tags.
7. Criar receitas principais e subreceitas.
8. Duplicar receitas para produzir variações.
9. Adicionar imagens às receitas e etapas.
10. Favoritar receitas.
11. Controlar o status de cada receita.
12. Excluir e recuperar receitas.
13. Exportar receitas individualmente.
14. Exportar e restaurar toda a biblioteca.
15. Utilizar o sistema pelo computador e celular.

**Diretriz principal:** construir uma aplicação simples de operar, mas com uma estrutura de dados consistente, preparada para crescer sem precisar reconstruir o sistema.

A prioridade é garantir que todas as receitas estejam bem armazenadas, sejam fáceis de encontrar e possam ser organizadas e modificadas sem perda de informações.
