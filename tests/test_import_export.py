import io
import json
import zipfile
import unittest
from run import app
from app.extensions import db
from app.models import Recipe, Ingredient, Step, Tip, Tag, Category
from app.services.recipe_service import RecipeService
from app.services.import_service import ImportService
from app.services.export_service import ExportService

class ImportExportTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

        # Limpar registros
        db.session.query(Ingredient).delete()
        db.session.query(Step).delete()
        db.session.query(Tip).delete()
        db.session.query(Recipe).delete()
        db.session.query(Tag).delete()
        db.session.query(Category).delete()
        db.session.commit()

    def tearDown(self):
        db.session.query(Ingredient).delete()
        db.session.query(Step).delete()
        db.session.query(Tip).delete()
        db.session.query(Recipe).delete()
        db.session.commit()
        self.app_context.pop()

    def test_import_json_schema(self):
        """Testa importação de JSON estruturado conforme especificação §11.3."""
        json_data = {
            "title": "Bolo de Cenoura com Cobertura",
            "description": "Bolo tradicional fofinho com cobertura de chocolate.",
            "category": "Doces e Sobremesas",
            "tags": ["Fácil", "Sobremesa"],
            "difficulty": "facil",
            "times": {
                "prep_minutes": 20,
                "cook_minutes": 40
            },
            "yield": {
                "quantity": 8,
                "unit": "porções"
            },
            "ingredients": [
                {"name": "cenoura", "quantity": 3, "unit": "unidades", "notes": "médias picadas"},
                {"name": "açúcar", "quantity": 2, "unit": "xícaras", "notes": ""}
            ],
            "steps": [
                {"text": "Bata no liquidificador as cenouras, ovos e óleo.", "duration_minutes": 5},
                {"text": "Misture com a farinha e o fermento.", "duration_minutes": None}
            ],
            "tips": [
                {"text": "Não bata a massa com a farinha por muito tempo para não solar."}
            ]
        }

        parsed = ImportService.parse_json(json.dumps(json_data))
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["title"], "Bolo de Cenoura com Cobertura")
        self.assertEqual(len(parsed["ingredients"]), 2)
        self.assertEqual(len(parsed["steps"]), 2)
        self.assertEqual(len(parsed["tips"]), 1)

        # Salvar receita importada
        category = Category(name=parsed["category_name"])
        db.session.add(category)
        db.session.flush()
        parsed["category_id"] = category.id

        recipe = RecipeService.create_recipe(parsed)
        self.assertIsNotNone(recipe.id)
        self.assertEqual(recipe.title, "Bolo de Cenoura com Cobertura")
        self.assertEqual(recipe.category.name, "Doces e Sobremesas")
        self.assertEqual(len(recipe.ingredients), 2)
        self.assertEqual(len(recipe.tags), 2)

    def test_import_json_with_null_fields(self):
        """Testa importação de JSON com campos opcionais null (sem description ou yield_unit)."""
        json_data = {
            "title": "Café Coado Simples",
            "description": None,
            "yield": {"quantity": None, "unit": None},
            "ingredients": [
                {"group": None, "quantity": 2, "unit": "colheres de sopa", "name": "pó de café", "notes": None}
            ],
            "steps": [
                {"title": None, "text": "Passe a água quente pelo pó.", "duration_minutes": None}
            ],
            "tips": []
        }
        parsed = ImportService.parse_json(json.dumps(json_data))
        recipe = RecipeService.create_recipe(parsed)
        self.assertEqual(recipe.title, "Café Coado Simples")
        self.assertIsNone(recipe.description)
        self.assertIsNone(recipe.yield_unit)

    def test_import_with_parent_recipe(self):
        """Testa importação associando a receita principal (subreceita)."""
        main_recipe = RecipeService.create_recipe({
            "title": "Bolo Base",
            "ingredients": [{"name": "farinha", "quantity": 1}],
            "steps": [{"instructions": "Asse"}]
        })

        # Testar via rota confirm
        response = self.client.post("/import/confirm", data={
            "recipe_data": json.dumps({
                "title": "Calda de Chocolate",
                "parent_recipe_id": main_recipe.id,
                "ingredients": [{"name": "chocolate", "quantity": 100, "unit": "g"}],
                "steps": [{"instructions": "Derreta"}]
            })
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)

        sub = Recipe.query.filter_by(title="Calda de Chocolate").first()
        self.assertIsNotNone(sub)
        self.assertEqual(sub.parent_recipe_id, main_recipe.id)

    def test_import_invalid_json(self):
        """Testa rejeição graciosa de JSON corrompido ou inválido."""
        with self.assertRaises(ValueError):
            ImportService.parse_json("{invalid_json: 123")

    def test_import_markdown(self):
        """Testa importação de receita formatada em Markdown (§11.5)."""
        md_content = """# Torta de Frango Cremosa

## Descrição
Deliciosa torta de liquidificador recheada com frango desfiado.

## Categoria
Pratos Principais

## Tags
Frango, Forno

## Rendimento
6 porções

## Tempo de Preparo
25 minutos

## Tempo de Cozimento
45 minutos

## Ingredientes
- 500 g de peito de frango cozido e desfiado
- 3 ovos
- 2 xícaras de leite

## Modo de Preparo
1. Bata no liquidificador os ovos, o leite e o óleo.
2. Adicione a farinha aos poucos até obter massa homogênea.
3. Despeje metade em uma forma, recheie com frango e cubra com o restante.

## Dicas
- Se desejar, adicione requeijão no recheio.
"""
        parsed = ImportService.parse_markdown(md_content)
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["title"], "Torta de Frango Cremosa")
        self.assertEqual(len(parsed["ingredients"]), 3)
        self.assertEqual(len(parsed["steps"]), 3)
        self.assertEqual(len(parsed["tips"]), 1)
        self.assertEqual(parsed["prep_minutes"], 25)
        self.assertEqual(parsed["cook_minutes"], 45)

        # Salvar receita
        recipe = RecipeService.create_recipe(parsed)
        self.assertIsNotNone(recipe.id)
        self.assertEqual(recipe.title, "Torta de Frango Cremosa")

    def test_import_free_text(self):
        """Testa importação e heurística de texto livre não estruturado (§11.6)."""
        text = """Panqueca Americana

Ingredientes:
- 1 xícara de farinha de trigo
- 2 colheres de sopa de açúcar
- 1 colher de chá de fermento
- 1 xícara de leite
- 1 ovo

Modo de Preparo:
1. Misture os ingredientes secos em uma tigela.
2. Adicione o ovo batido e o leite aos poucos.
3. Frite porções em fogo baixo em frigideira untada até dourar.

Dicas:
- Sirva com mel ou geleia de frutas vermelhas.
"""
        parsed = ImportService.parse_plain_text(text)
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed["title"], "Panqueca Americana")
        self.assertTrue(len(parsed["ingredients"]) >= 4)
        self.assertTrue(len(parsed["steps"]) >= 2)
        self.assertTrue(len(parsed["tips"]) >= 1)

    def test_export_recipe_json_and_markdown(self):
        """Testa exportação individual em JSON e Markdown e verifica integridade."""
        recipe_data = {
            "title": "Mousse de Maracujá",
            "description": "Sobremesa rápida com 3 ingredientes.",
            "prep_minutes": 10,
            "cook_minutes": 0,
            "yield_quantity": 4,
            "yield_unit": "porções",
            "difficulty": "facil",
            "ingredients": [
                {"name": "leite condensado", "quantity": "1", "unit": "lata", "notes": ""},
                {"name": "creme de leite", "quantity": "1", "unit": "caixinha", "notes": ""},
                {"name": "suco de maracujá", "quantity": "1", "unit": "xícara", "notes": ""}
            ],
            "steps": [
                {"instructions": "Bata tudo no liquidificador por 5 minutos.", "duration_minutes": 5},
                {"instructions": "Leve à geladeira por 2 horas.", "duration_minutes": 120}
            ],
            "tips": [
                {"content": "Decore com sementes de maracujá fresco."}
            ]
        }
        recipe = RecipeService.create_recipe(recipe_data)

        # JSON Export
        exported_json = ExportService.export_recipe_json(recipe)
        self.assertEqual(exported_json["title"], "Mousse de Maracujá")
        self.assertEqual(len(exported_json["ingredients"]), 3)
        self.assertEqual(len(exported_json["steps"]), 2)
        self.assertEqual(len(exported_json["tips"]), 1)

        # Markdown Export
        md_text = ExportService.export_recipe_markdown(recipe)
        self.assertIn("# Mousse de Maracujá", md_text)
        self.assertIn("## Ingredientes", md_text)
        self.assertIn("leite condensado", md_text)
        self.assertIn("## Modo de Preparo", md_text)
        self.assertIn("## Dicas", md_text)

        # ZIP Individual Export
        zip_buf = ExportService.export_recipe_zip(recipe)
        with zipfile.ZipFile(zip_buf, "r") as zf:
            files = zf.namelist()
            self.assertIn("recipe.json", files)
            self.assertIn("recipe.md", files)

    def test_export_all_and_restore_library(self):
        """Testa exportação da biblioteca inteira em ZIP e restauração completa com rollback de segurança."""
        # Criar duas receitas
        r1 = RecipeService.create_recipe({
            "title": "Molho Pesto Genovês",
            "description": "Molho clássico italiano.",
            "ingredients": [{"name": "manjericão", "quantity": "2", "unit": "xícaras", "notes": ""}],
            "steps": [{"instructions": "Triture as folhas com pinoli e azeite."}],
            "tips": []
        })

        r2 = RecipeService.create_recipe({
            "title": "Macarrão ao Pesto",
            "parent_recipe_id": r1.id,
            "description": "Massa fresca envolvida no pesto.",
            "ingredients": [{"name": "espaguete", "quantity": "400", "unit": "g", "notes": ""}],
            "steps": [{"instructions": "Cozinhe a massa al dente e misture ao pesto."}],
            "tips": []
        })

        # Exportar arquivo ZIP de biblioteca
        backup_zip = ExportService.export_library_zip()
        self.assertIsNotNone(backup_zip)

        with zipfile.ZipFile(backup_zip, "r") as zf:
            names = zf.namelist()
            self.assertIn("manifest.json", names)
            self.assertIn("database.json", names)

        # Simular limpeza do banco
        db.session.query(Ingredient).delete()
        db.session.query(Step).delete()
        db.session.query(Recipe).delete()
        db.session.commit()
        self.assertEqual(Recipe.query.count(), 0)

        # Restaurar a partir do ZIP
        backup_zip.seek(0)
        res = ExportService.restore_library_zip(backup_zip)
        self.assertIsNotNone(res)

        # Verificar se as receitas e vínculo foram restaurados
        recipes = Recipe.query.all()
        self.assertEqual(len(recipes), 2)
        titles = [r.title for r in recipes]
        self.assertIn("Molho Pesto Genovês", titles)
        self.assertIn("Macarrão ao Pesto", titles)
