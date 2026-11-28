# Sistema de Gerenciamento de Receitas

Aplicação web completa, responsiva e modular para armazenamento, organização, pesquisa, importação, exportação e preparação de receitas culinárias. Funciona 100% offline, localmente e sem dependência de serviços externos ou APIs pagas.

---

## 🛠️ Stack Tecnológica

- **Backend:** Python 3.12, Flask, Flask-SQLAlchemy, Flask-Migrate (Alembic), Flask-WTF (CSRF), Pillow, Markdown, APScheduler, python-dotenv
- **Frontend:** HTML5, CSS3, JavaScript puro (Vanilla JS), Bootstrap 5.3, Bootstrap Icons, Jinja2
- **Banco de Dados:** SQLite (com integridade referencial `PRAGMA foreign_keys = ON` ativado obrigatoriamente)
- **Containerização:** Docker e Docker Compose

---

## 🚀 Principais Funcionalidades

1. **Gestão Completa de Receitas (CRUD):**
   - Criação e edição intuitivas com ingredientes agrupáveis, passos ordenáveis e dicas culinárias.
   - Cálculo automático de rendimento e porções.
   - Marcador de status (*Não testada*, *Testada*, *Aprovada*, *Precisa de ajustes*) e receitas favoritas.

2. **Categorias e Tags Hierárquicas:**
   - Categorias em árvore infinita sem ciclos e exclusão segura que preserva receitas.
   - Tags coloridas com normalização sem acentos e contagem dinâmica.

3. **Subreceitas e Duplicação Inteligente:**
   - Vinculação de receitas filhas (ex: molhos, massas base, recheios).
   - Duplicação profunda: gera clones 100% independentes de ingredientes, passos, dicas, tags e fotos físicas.
   - Desvinculação para tornar receitas autônomas sem risco de orfandade.

4. **Gerenciamento Seguro de Imagens:**
   - Validação de magic bytes via Pillow, redimensionamento proporcional (máx. 1920px), conversão automática para formato moderno `.webp` e geração de miniaturas leves (`_thumb.webp`).
   - Galeria de fotos, foto de capa destacada e fotos individuais por passo do preparo.

5. **Pesquisa Rápida e Filtros Avançados:**
   - Pesquisa global multi-palavra e multi-campo (título, ingredientes, passos, dicas, tags e categorias).
   - Normalização NFKD: busca sem sensibilidade a acentos ou maiúsculas/minúsculas.
   - Filtro específico de ingredientes com modos **Contém TODOS (AND)** e **Contém QUALQUER UM (OR)**.
   - Alternância entre visualização em Grade de Cards e Lista Compacta.

6. **Importação e Exportação Flexível:**
   - **Importação:** Suporta arquivos estruturados JSON (Schema 1.0), arquivos Markdown (.md) e texto livre não estruturado via heurística de seções.
   - **Exportação:** Exportação individual em JSON, Markdown e pacotes ZIP com fotos.
   - **Backup e Restauração:** Exportação completa da biblioteca em ZIP com restauração transacional e backup de segurança automático pré-restauração.

7. **Lixeira Lógica e Segurança:**
   - Soft-delete com preservação de subreceitas.
   - Exclusão permanente com remoção física de imagens não compartilhadas.
   - Proteção CSRF ativada e sanitização contra Directory Traversal.

8. **Backups Automáticos e Agendamento:**
   - Agendamento diário com APScheduler.
   - Política de retenção configurável (padrão 30 dias).
   - Painel de configurações com estatísticas do sistema (armazenamento, receitas, fotos).

9. **Interface Responsiva e Mobile-First:**
   - Barra inferior de navegação móvel com touch targets confortáveis (mínimo 44px).
   - Menu lateral offcanvas para smartphones e tablets.
   - Modo de preparo com checklist interativo persistido em `localStorage`.

---

## 📐 Decisões Técnicas e Trade-offs

- **Sem Autenticação na v1:** A aplicação foi projetada para uso pessoal/doméstico local sem necessidade de tela de login ou senhas.
- **Campo Único para Ingredientes (`notes`):** Unificação de notas e complementos em um único campo limpo, evitando dispersão de dados.
- **Lixeira Permanente até Exclusão Manual:** Sem expiração automática de 30 dias na lixeira para evitar perda acidental de receitas queridas do usuário.
- **Normalização SQLite sem Extensões C:** Para garantir portabilidade multiplataforma sem compilação de binários C complexos no SQLite, a busca insensível a acentos utiliza normalização Unicode NFKD em memória e colunas normalizadas.

---

## 📂 Estrutura de Diretórios

```text
Organizador_de_Receitas/
├── app/
│   ├── config.py              # Configurações do ambiente
│   ├── extensions.py          # Inicialização SQLAlchemy, Migrate e CSRF
│   ├── models/                # Modelos ORM (Recipe, Ingredient, Step, etc.)
│   ├── routes/                # Blueprints das rotas (recipes, categories, etc.)
│   ├── services/              # Camada de lógica de negócio e serviços
│   ├── static/                # Folhas de estilo, JS puro e imagens
│   └── templates/             # Templates HTML com Jinja2 e Bootstrap 5
├── backups/                   # Diretório de cópias de segurança (.zip)
├── instance/                  # Banco SQLite (recipes.db) e uploads locais
├── migrations/                # Histórico de migrações Alembic
├── tests/                     # Suíte de testes automatizados (47 testes)
├── Dockerfile                 # Configuração de build do contêiner Docker
├── docker-compose.yml         # Orquestração do contêiner com volumes persistentes
├── requirements.txt           # Dependências do projeto
├── run.py                     # Ponto de entrada da aplicação Flask
└── README.md                  # Este documento
```

---

## 💻 Como Executar Localmente

### Pré-requisitos
- Python 3.12 ou superior
- Virtualenv

### 1. Criar e Ativar Ambiente Virtual
```bash
python3 -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

### 2. Instalar Dependências
```bash
pip install -r requirements.txt
```

### 3. Configurar Variáveis de Ambiente
Copie o arquivo de exemplo:
```bash
cp .env.example .env
```

### 4. Executar Migrações do Banco
```bash
flask db upgrade
```

*(Opcional) Popular categorias e tags iniciais padrão:*
```bash
python3 scripts/seed_categories.py
```

### 5. Iniciar o Servidor
```bash
python3 run.py
```
Acesse a aplicação no navegador em: `http://localhost:5000`

---

## 🐳 Como Executar com Docker

Para rodar a aplicação em um ambiente isolado com Docker Compose:

```bash
docker compose up -d --build
```

A aplicação estará disponível em `http://localhost:5000`.
Os dados do banco SQLite (`receitas_data`) e os backups (`receitas_backups`) utilizam volumes nomeados e são preservados mesmo ao reiniciar os contêineres.

Para parar o contêiner:
```bash
docker compose down
```

---

## 🧪 Suíte de Testes Automatizados

O sistema conta com suíte de testes unitários e de integração cobrindo modelos, serviços, CRUD, busca, duplicação, importação/exportação, lixeira, CSRF e backups.

Para executar todos os 47 testes:
```bash
./venv/bin/python3 -m unittest discover tests
```

---

## 📄 Licença
Distribuído sob licença livre para uso pessoal e educacional.
