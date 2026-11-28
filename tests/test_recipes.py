import unittest
from run import app
from app.extensions import db
from app.models.recipe import Recipe
from app.models.ingredient import Ingredient
from app.models.step import Step
from app.models.tip import Tip
from app.services.recipe_service import RecipeService

class RecipeCRUDTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

    def tearDown(self):
        # Limpar registros de teste
        Recipe.query.delete()
        Ingredient.query.delete()
        Step.query.delete()
        Tip.query.delete()
        db.session.commit()
        self.app_context.pop()

    def test_create_recipe_with_only_title(self):
        recipe = RecipeService.create_recipe({"title": "Receita Simples"})
        self.assertIsNotNone(recipe.id)
        self.assertEqual(recipe.title, "Receita Simples")
        self.assertEqual(len(recipe.ingredients), 0)
        self.assertEqual(len(recipe.steps), 0)
        self.assertEqual(len(recipe.tips), 0)

    def test_create_recipe_without_title_raises_error(self):
        with self.assertRaises(ValueError):
            RecipeService.create_recipe({"title": ""})

    def test_etapa2_acceptance_criteria_complete_recipe(self):
        """
        Critério de conclusão da Etapa 2:
        - Cadastrar receita completa com 5+ ingredientes (com grupos), 4+ passos, 2+ dicas
        - Visualizar
        - Editar título e reordenar ingredientes
        - Salvar e verificar persistência
        """
        payload = {
            "title": "Bolo de Cenoura Tradicional",
            "description": "Bolo caseiro fofinho com cobertura de chocolate crocante.",
            "yield_quantity": 8,
            "yield_unit": "porções",
            "prep_minutes": 20,
            "cook_minutes": 40,
            "rest_minutes": 10,
            "difficulty": "facil",
            "status": "aprovada",
            "favorite": True,
            "ingredients": [
                {"group_name": "Massa", "quantity": 3, "unit": "unidades", "name": "Cenoura", "notes": "médias raladas"},
                {"group_name": "Massa", "quantity": 4, "unit": "unidades", "name": "Ovo", "notes": "em temperatura ambiente"},
                {"group_name": "Massa", "quantity": 0.5, "unit": "xícara", "name": "Óleo", "notes": "de girassol ou milho"},
                {"group_name": "Massa", "quantity": 2, "unit": "xícaras", "name": "Açúcar", "notes": "refinado"},
                {"group_name": "Massa", "quantity": 2.5, "unit": "xícaras", "name": "Farinha de trigo", "notes": "peneirada"},
                {"group_name": "Massa", "quantity": 1, "unit": "colher de sopa", "name": "Fermento em pó", "notes": ""},
                {"group_name": "Cobertura", "quantity": 1, "unit": "colher de sopa", "name": "Manteiga", "notes": ""},
                {"group_name": "Cobertura", "quantity": 3, "unit": "colheres de sopa", "name": "Chocolate em pó", "notes": "50% cacau"}
            ],
            "steps": [
                {"title": "Bater os líquidos", "instructions": "Bata no liquidificador a cenoura, os ovos e o óleo até ficar homogêneo.", "duration_minutes": 5, "temperature": None, "temperature_unit": "C", "notes": "Cerca de 3 a 5 minutos."},
                {"title": "Misturar secos", "instructions": "Transfira para uma tigela e acrescente o açúcar e a farinha peneirada aos poucos.", "duration_minutes": 5, "temperature": None, "temperature_unit": "C", "notes": "Misture com fouet delicadamente."},
                {"title": "Adicionar fermento e assar", "instructions": "Incorpore o fermento delicadamente e leve ao forno em forma untada.", "duration_minutes": 40, "temperature": 180, "temperature_unit": "C", "notes": "Forno pré-aquecido."},
                {"title": "Fazer a cobertura", "instructions": "Em uma panela, misture a manteiga e o chocolate até ferver e despeje sobre o bolo morno.", "duration_minutes": 5, "temperature": None, "temperature_unit": "C", "notes": "Mexer sempre."}
            ],
            "tips": [
                {"type": "dica", "content": "Não bata a farinha no liquidificador para não desenvolver glúten e solar o bolo."},
                {"type": "conservacao", "content": "Pode ser conservado em pote fechado por até 4 dias."}
            ]
        }

        # 1. Cadastrar
        recipe = RecipeService.create_recipe(payload)
        recipe_id = recipe.id
        self.assertIsNotNone(recipe_id)

        # 2. Visualizar
        view_resp = self.client.get(f"/recipes/{recipe_id}")
        self.assertEqual(view_resp.status_code, 200)
        html = view_resp.get_data(as_text=True)
        self.assertIn("Bolo de Cenoura Tradicional", html)
        self.assertIn("Cenoura", html)
        self.assertIn("Chocolate em pó", html)
        self.assertIn("Bater os líquidos", html)
        self.assertIn("Não bata a farinha", html)

        # 3. Editar título e reordenar ingredientes
        # Invertemos a ordem: Chocolate em pó primeiro, Cenoura por último
        update_payload = {
            "title": "Bolo de Cenoura Fofinho Especial",
            "description": "Versão aperfeiçoada com cobertura extra.",
            "yield_quantity": 10,
            "yield_unit": "porções",
            "prep_minutes": 25,
            "cook_minutes": 40,
            "rest_minutes": 10,
            "difficulty": "medio",
            "status": "aprovada",
            "favorite": True,
            "ingredients": [
                {"group_name": "Cobertura", "quantity": 3, "unit": "colheres de sopa", "name": "Chocolate em pó", "notes": "50% cacau"},
                {"group_name": "Massa", "quantity": 4, "unit": "unidades", "name": "Ovo", "notes": "em temperatura ambiente"},
                {"group_name": "Massa", "quantity": 0.5, "unit": "xícara", "name": "Óleo", "notes": "de girassol ou milho"},
                {"group_name": "Massa", "quantity": 2, "unit": "xícaras", "name": "Açúcar", "notes": "refinado"},
                {"group_name": "Massa", "quantity": 3, "unit": "unidades", "name": "Cenoura", "notes": "médias raladas"}
            ],
            "steps": payload["steps"],
            "tips": payload["tips"]
        }

        updated_recipe = RecipeService.update_recipe(recipe, update_payload)

        # 4. Recarregar do banco e verificar persistência
        db.session.expire_all()
        reloaded = db.session.get(Recipe, recipe_id)
        self.assertEqual(reloaded.title, "Bolo de Cenoura Fofinho Especial")
        self.assertEqual(reloaded.yield_quantity, 10.0)
        self.assertEqual(len(reloaded.ingredients), 5)

        # Verificar se a reordenação persistiu
        ordered_names = [ing.name for ing in reloaded.ingredients]
        self.assertEqual(ordered_names[0], "Chocolate em pó")
        self.assertEqual(ordered_names[-1], "Cenoura")

    def test_soft_delete_and_restore(self):
        recipe = RecipeService.create_recipe({"title": "Receita para Exclusão"})
        self.assertIsNone(recipe.deleted_at)

        # Soft delete
        RecipeService.soft_delete(recipe.id)
        self.assertIsNotNone(recipe.deleted_at)

        # Não deve aparecer na listagem normal
        active_recipes = RecipeService.list_all().items
        self.assertNotIn(recipe, active_recipes)

        # Restaurar
        RecipeService.restore(recipe.id)
        self.assertIsNone(recipe.deleted_at)
        active_recipes_after = RecipeService.list_all().items
        self.assertIn(recipe, active_recipes_after)

    def test_toggle_favorite(self):
        recipe = RecipeService.create_recipe({"title": "Receita Favorita", "favorite": False})
        self.assertFalse(recipe.favorite)

        is_fav = RecipeService.toggle_favorite(recipe.id)
        self.assertTrue(is_fav)
        self.assertTrue(recipe.favorite)

        is_fav2 = RecipeService.toggle_favorite(recipe.id)
        self.assertFalse(is_fav2)
        self.assertFalse(recipe.favorite)

if __name__ == "__main__":
    unittest.main()
