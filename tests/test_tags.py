import unittest
from run import app
from app.extensions import db
from app.models.tag import Tag
from app.models.recipe import Recipe
from app.services.tag_service import TagService
from app.services.recipe_service import RecipeService

class TagTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        Recipe.query.delete()
        Tag.query.delete()
        db.session.commit()

    def tearDown(self):
        Recipe.query.delete()
        Tag.query.delete()
        db.session.commit()
        self.app_context.pop()

    def test_create_tag_and_deduplication(self):
        """Testa criação e prevenção de duplicatas ignorando maiúsculas e acentos (§7.4)."""
        tag1 = TagService.create_tag(name="Fácil", color="#28a745")
        self.assertIsNotNone(tag1.id)
        self.assertEqual(tag1.normalized_name, "facil")

        # Tentativa de duplicar com maiúsculas/sem acento
        with self.assertRaises(ValueError):
            TagService.create_tag(name="facil")

        with self.assertRaises(ValueError):
            TagService.create_tag(name="  FACIL  ")

    def test_sync_recipe_tags(self):
        """Testa associação de múltiplas tags com receitas."""
        tag1 = TagService.create_tag(name="Rápida")
        tag2 = TagService.create_tag(name="Econômica")

        recipe = RecipeService.create_recipe({
            "title": "Omelete Simples",
            "tags": [tag1.id, tag2.id, "Air fryer"]  # deve associar existentes e criar nova
        })

        db.session.expire_all()
        reloaded = db.session.get(Recipe, recipe.id)
        self.assertEqual(len(reloaded.tags), 3)

        tag_names = {t.name for t in reloaded.tags}
        self.assertIn("Rápida", tag_names)
        self.assertIn("Econômica", tag_names)
        self.assertIn("Air fryer", tag_names)

    def test_delete_tag_preserves_recipe(self):
        """Excluir uma tag deve desvinculá-la mas preservar a receita intacta (§7.4)."""
        tag = TagService.create_tag(name="Sem glúten")
        recipe = RecipeService.create_recipe({
            "title": "Bolo sem glúten",
            "tags": [tag.id]
        })

        self.assertEqual(len(recipe.tags), 1)

        # Excluir tag
        TagService.delete_tag(tag.id)

        # Tag foi excluída
        self.assertIsNone(TagService.get_by_id(tag.id))

        # Receita permanece intacta
        db.session.expire_all()
        reloaded_recipe = db.session.get(Recipe, recipe.id)
        self.assertIsNotNone(reloaded_recipe)
        self.assertEqual(len(reloaded_recipe.tags), 0)

    def test_tag_recipe_count(self):
        """Testa contagem correta de receitas ativas por tag."""
        tag = TagService.create_tag(name="Vegetariana")
        r1 = RecipeService.create_recipe({"title": "Salada", "tags": [tag.id]})
        r2 = RecipeService.create_recipe({"title": "Sopa", "tags": [tag.id]})

        counts = TagService.list_all_with_counts()
        self.assertEqual(len(counts), 1)
        self.assertEqual(counts[0]["recipe_count"], 2)

        # Se r1 for movida para lixeira, contagem deve ser 1
        RecipeService.soft_delete(r1.id)
        counts_after = TagService.list_all_with_counts()
        self.assertEqual(counts_after[0]["recipe_count"], 1)

if __name__ == "__main__":
    unittest.main()
