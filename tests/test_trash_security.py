import unittest
from run import app
from app.extensions import db
from app.models.recipe import Recipe
from app.models.ingredient import Ingredient
from app.models.step import Step
from app.models.tip import Tip
from app.services.recipe_service import RecipeService

class TrashSecurityTestCase(unittest.TestCase):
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
        db.session.commit()

    def tearDown(self):
        db.session.query(Ingredient).delete()
        db.session.query(Step).delete()
        db.session.query(Tip).delete()
        db.session.query(Recipe).delete()
        db.session.commit()
        self.app_context.pop()

    def test_soft_delete_and_visibility(self):
        """Testa se mover para lixeira oculta da lista principal e exibe na lixeira (§13.1)."""
        recipe = RecipeService.create_recipe({
            "title": "Bolo de Milho",
            "ingredients": [{"name": "milho", "quantity": 1, "unit": "lata"}],
            "steps": [{"instructions": "Bata tudo no liquidificador."}]
        })

        # Antes de deletar
        active_recipes = RecipeService.list_all()
        self.assertEqual(active_recipes.total, 1)

        # Mover para lixeira
        RecipeService.soft_delete(recipe.id)

        # Na biblioteca principal: deve estar vazia
        active_recipes = RecipeService.list_all()
        self.assertEqual(active_recipes.total, 0)

        # Na lixeira: deve aparecer
        trashed = Recipe.query.filter(Recipe.deleted_at.is_not(None)).all()
        self.assertEqual(len(trashed), 1)
        self.assertEqual(trashed[0].id, recipe.id)

    def test_restore_from_trash(self):
        """Testa se restaurar recupera a receita na biblioteca com todos os dados íntegros (§13.2)."""
        recipe = RecipeService.create_recipe({
            "title": "Pão Caseiro",
            "ingredients": [{"name": "farinha", "quantity": 500, "unit": "g"}],
            "steps": [{"instructions": "Sove por 15 minutos."}]
        })
        RecipeService.soft_delete(recipe.id)

        # Restaurar
        RecipeService.restore(recipe.id)

        # Deve reaparecer na biblioteca principal
        active_recipes = RecipeService.list_all()
        self.assertEqual(active_recipes.total, 1)
        self.assertEqual(active_recipes.items[0].title, "Pão Caseiro")
        self.assertIsNone(active_recipes.items[0].deleted_at)

    def test_permanent_delete_and_cascade(self):
        """Testa exclusão definitiva e integridade referencial com subreceitas (§13.3)."""
        # Receita principal
        parent = RecipeService.create_recipe({
            "title": "Massa de Pizza",
            "ingredients": [{"name": "farinha", "quantity": 1, "unit": "kg"}],
            "steps": [{"instructions": "Deixe descansar por 1 hora."}],
            "tips": [{"content": "Use fermento biológico fresco."}]
        })

        # Subreceita filha
        child = RecipeService.create_recipe({
            "title": "Pizza Margherita",
            "parent_recipe_id": parent.id,
            "ingredients": [{"name": "queijo", "quantity": 200, "unit": "g"}],
            "steps": [{"instructions": "Asse em forno alto."}]
        })

        # Mover para lixeira
        RecipeService.soft_delete(parent.id, unlink_subrecipes=False)

        # Excluir permanentemente o pai
        RecipeService.permanent_delete(parent.id)

        # Pai não existe mais no SQLite
        self.assertIsNone(RecipeService.get_by_id(parent.id, include_deleted=True))
        self.assertEqual(Ingredient.query.filter_by(recipe_id=parent.id).count(), 0)
        self.assertEqual(Step.query.filter_by(recipe_id=parent.id).count(), 0)
        self.assertEqual(Tip.query.filter_by(recipe_id=parent.id).count(), 0)

        # Filha deve continuar existindo e ter sido desvinculada para não quebrar
        child_refreshed = RecipeService.get_by_id(child.id)
        self.assertIsNotNone(child_refreshed)
        self.assertIsNone(child_refreshed.parent_recipe_id)

    def test_empty_trash(self):
        """Testa esvaziamento total da lixeira (§13.3)."""
        r1 = RecipeService.create_recipe({"title": "R1", "ingredients": [{"name": "A"}], "steps": [{"instructions": "B"}]})
        r2 = RecipeService.create_recipe({"title": "R2", "ingredients": [{"name": "C"}], "steps": [{"instructions": "D"}]})
        r3 = RecipeService.create_recipe({"title": "R3", "ingredients": [{"name": "E"}], "steps": [{"instructions": "F"}]})

        # Mover 2 para lixeira
        RecipeService.soft_delete(r1.id)
        RecipeService.soft_delete(r2.id)

        self.assertEqual(Recipe.query.filter(Recipe.deleted_at.is_not(None)).count(), 2)

        # Esvaziar lixeira
        count = RecipeService.empty_trash()
        self.assertEqual(count, 2)
        self.assertEqual(Recipe.query.filter(Recipe.deleted_at.is_not(None)).count(), 0)

        # R3 continua ativa na biblioteca
        self.assertEqual(RecipeService.list_all().total, 1)

    def test_csrf_protection_blocks_post_without_token(self):
        """Testa se CSRFProtect bloqueia requisição POST sem token com status 400 (§2.3)."""
        # Habilitar CSRF temporariamente para este teste
        self.app.config["WTF_CSRF_ENABLED"] = True
        try:
            client = self.app.test_client()
            # Tentar criar receita via POST sem token CSRF
            response = client.post("/recipes/new", data={"title": "Hack Attack"}, follow_redirects=False)
            self.assertEqual(response.status_code, 400)
        finally:
            self.app.config["WTF_CSRF_ENABLED"] = False

    def test_path_traversal_prevention(self):
        """Testa prevenção contra Directory Traversal nos uploads."""
        client = self.app.test_client()
        # Tentativa de ler arquivo do sistema fora de uploads
        response = client.get("/uploads/../../../../etc/passwd")
        # Werkzeug/Flask bloqueia com 404 Not Found
        self.assertEqual(response.status_code, 404)
