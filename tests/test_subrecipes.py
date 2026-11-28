import unittest
from run import app
from app.extensions import db
from app.models.recipe import Recipe
from app.models.ingredient import Ingredient
from app.services.recipe_service import RecipeService

class SubrecipeTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

    def tearDown(self):
        Recipe.query.delete()
        Ingredient.query.delete()
        db.session.commit()
        self.app_context.pop()

    def test_etapa4_acceptance_criteria_hierarchy_and_independence(self):
        """
        Critério de conclusão da Etapa 4 (§5):
        - Criar 'Bolo de cenoura'
        - Duplicar como 'Bolo de cenoura fit'
        - Vincular como subreceita
        - Criar sub-subreceita ('Bolo de cenoura fit de caneca')
        - Editar subreceita sem alterar receita pai (independência total)
        - Desvincular e verificar independência
        """
        # 1. Criar 'Bolo de cenoura'
        parent = RecipeService.create_recipe({
            "title": "Bolo de Cenoura Tradicional",
            "ingredients": [
                {"name": "Cenoura", "quantity": 3, "unit": "unidades"},
                {"name": "Açúcar", "quantity": 2, "unit": "xícaras"},
                {"name": "Óleo", "quantity": 1, "unit": "xícara"}
            ],
            "steps": [
                {"instructions": "Bater tudo no liquidificador."}
            ],
            "tips": [
                {"content": "Dica da receita tradicional."}
            ]
        })
        self.assertIsNone(parent.parent_recipe_id)

        # 2. Duplicar como 'Bolo de cenoura fit' vinculando como subreceita
        sub1 = RecipeService.duplicate_recipe(
            recipe_id=parent.id,
            new_title="Bolo de Cenoura Fit",
            make_subrecipe_of=parent.id
        )
        self.assertIsNotNone(sub1.id)
        self.assertNotEqual(sub1.id, parent.id)
        self.assertEqual(sub1.parent_recipe_id, parent.id)

        # 3. Criar sub-subreceita 'Bolo de cenoura fit de caneca'
        sub2 = RecipeService.create_subrecipe(
            parent_id=sub1.id,
            data={"title": "Bolo de Cenoura Fit de Caneca"}
        )
        self.assertEqual(sub2.parent_recipe_id, sub1.id)

        # Verificar cadeia de ancestrais (hierarquia multinível §5.2)
        chain = sub2.hierarchy_chain
        self.assertEqual(len(chain), 2)
        self.assertEqual(chain[0].id, parent.id)
        self.assertEqual(chain[1].id, sub1.id)

        # 4. Editar subreceita sem alterar pai (Independência total de dados §5.3)
        # Na subreceita fit, substituímos açúcar por adoçante
        RecipeService.update_recipe(sub1, {
            "title": "Bolo de Cenoura Fit com Xilitol",
            "ingredients": [
                {"name": "Cenoura", "quantity": 3, "unit": "unidades"},
                {"name": "Xilitol", "quantity": 1, "unit": "xícara"}
            ],
            "steps": [
                {"instructions": "Misturar delicadamente sem batedeira."}
            ]
        })

        db.session.expire_all()
        parent_reloaded = db.session.get(Recipe, parent.id)
        sub1_reloaded = db.session.get(Recipe, sub1.id)

        # Pai deve manter 3 ingredientes originais com açúcar
        parent_ing_names = [i.name for i in parent_reloaded.ingredients]
        self.assertIn("Açúcar", parent_ing_names)
        self.assertNotIn("Xilitol", parent_ing_names)

        # Subreceita deve ter seus próprios ingredientes com Xilitol
        sub_ing_names = [i.name for i in sub1_reloaded.ingredients]
        self.assertIn("Xilitol", sub_ing_names)
        self.assertNotIn("Açúcar", sub_ing_names)

        # 5. Desvincular subreceita (§5.6)
        RecipeService.unlink_subrecipe(sub1.id)

        db.session.expire_all()
        sub1_unlinked = db.session.get(Recipe, sub1.id)
        self.assertIsNone(sub1_unlinked.parent_recipe_id)
        # Todos os dados permanecem intactos
        self.assertEqual(sub1_unlinked.title, "Bolo de Cenoura Fit com Xilitol")
        self.assertEqual(len(sub1_unlinked.ingredients), 2)

    def test_prevent_circular_relationships(self):
        """Impedir relacionamento circular entre receitas (§5.2)."""
        r1 = RecipeService.create_recipe({"title": "Receita 1"})
        r2 = RecipeService.create_recipe({"title": "Receita 2", "parent_recipe_id": r1.id})
        r3 = RecipeService.create_recipe({"title": "Receita 3", "parent_recipe_id": r2.id})

        # Não pode ser pai de si mesma
        with self.assertRaises(ValueError):
            RecipeService.update_recipe(r1, {"title": "Receita 1", "parent_recipe_id": r1.id})

        # Não pode ter como pai seu descendente r3
        with self.assertRaises(ValueError):
            RecipeService.update_recipe(r1, {"title": "Receita 1", "parent_recipe_id": r3.id})

    def test_delete_parent_recipe_preserves_subrecipes(self):
        """Ao excluir receita pai, as subreceitas são preservadas como independentes (§5.7)."""
        pai = RecipeService.create_recipe({"title": "Torta Salgada Tradicional"})
        filho = RecipeService.create_recipe({"title": "Torta Salgada de Frango", "parent_recipe_id": pai.id})

        self.assertEqual(filho.parent_recipe_id, pai.id)

        # Excluir pai com desvinculação automática de subreceitas
        RecipeService.soft_delete(pai.id, unlink_subrecipes=True)

        db.session.expire_all()
        pai_reloaded = db.session.get(Recipe, pai.id)
        filho_reloaded = db.session.get(Recipe, filho.id)

        self.assertIsNotNone(pai_reloaded.deleted_at)
        self.assertIsNone(filho_reloaded.deleted_at)
        self.assertIsNone(filho_reloaded.parent_recipe_id)

if __name__ == "__main__":
    unittest.main()
