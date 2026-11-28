import unittest
from run import app
from app.extensions import db
from app.models.category import Category
from app.models.recipe import Recipe
from app.services.category_service import CategoryService
from app.services.recipe_service import RecipeService

class CategoryTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        Recipe.query.delete()
        Category.query.delete()
        db.session.commit()

    def tearDown(self):
        Recipe.query.delete()
        Category.query.delete()
        db.session.commit()
        self.app_context.pop()

    def test_create_and_subcategories_tree(self):
        """Testa criação da árvore de categorias (ex: Doces -> Bolos, Doces -> Tortas)."""
        doces = CategoryService.create_category(name="Doces", description="Sobremesas")
        self.assertIsNotNone(doces.id)
        self.assertIsNone(doces.parent_id)

        bolos = CategoryService.create_category(name="Bolos", parent_id=doces.id)
        tortas = CategoryService.create_category(name="Tortas", parent_id=doces.id)

        self.assertEqual(bolos.parent_id, doces.id)
        self.assertEqual(tortas.parent_id, doces.id)
        self.assertEqual(len(doces.subcategories), 2)

    def test_prevent_duplicate_name_same_level(self):
        """Impedir categorias com mesmo nome no mesmo nível de hierarquia."""
        CategoryService.create_category(name="Doces")
        with self.assertRaises(ValueError):
            CategoryService.create_category(name="doces")  # case-insensitive

    def test_prevent_cycles(self):
        """Impedir relacionamento circular (uma categoria não pode ser filha de si mesma ou de descendentes)."""
        cat1 = CategoryService.create_category(name="Cat 1")
        cat2 = CategoryService.create_category(name="Cat 2", parent_id=cat1.id)
        cat3 = CategoryService.create_category(name="Cat 3", parent_id=cat2.id)

        # Não pode ser filha de si mesma
        with self.assertRaises(ValueError):
            CategoryService.update_category(category_id=cat1.id, name="Cat 1", parent_id=cat1.id)

        # Não pode ter como pai seu descendente cat3
        with self.assertRaises(ValueError):
            CategoryService.update_category(category_id=cat1.id, name="Cat 1", parent_id=cat3.id)

    def test_delete_category_never_deletes_recipes(self):
        """
        Critério §6.4: Ao excluir categoria utilizada:
        - Nunca excluir receitas automaticamente.
        - Permitir transferir para outra categoria ou deixar sem categoria.
        """
        doces = CategoryService.create_category(name="Doces")
        salgados = CategoryService.create_category(name="Salgados")

        # Criar 2 receitas em Doces
        r1 = RecipeService.create_recipe({"title": "Brigadeiro", "category_id": doces.id})
        r2 = RecipeService.create_recipe({"title": "Quindim", "category_id": doces.id})

        self.assertEqual(r1.category_id, doces.id)
        self.assertEqual(r2.category_id, doces.id)

        # Excluir categoria Doces reatribuindo para Salgados
        CategoryService.delete_category(category_id=doces.id, reassign_to_id=salgados.id)

        # Receitas devem continuar existindo com category_id alterado para Salgados
        db.session.expire_all()
        r1_after = db.session.get(Recipe, r1.id)
        r2_after = db.session.get(Recipe, r2.id)
        self.assertIsNotNone(r1_after)
        self.assertIsNotNone(r2_after)
        self.assertEqual(r1_after.category_id, salgados.id)
        self.assertEqual(r2_after.category_id, salgados.id)

        # Excluir Salgados sem destino (reassign_to_id=None)
        CategoryService.delete_category(category_id=salgados.id, reassign_to_id=None)

        db.session.expire_all()
        r1_final = db.session.get(Recipe, r1.id)
        self.assertIsNotNone(r1_final)
        self.assertIsNone(r1_final.category_id)

    def test_delete_category_preserves_subcategories(self):
        """Ao excluir uma categoria pai, suas subcategorias são promovidas."""
        pai = CategoryService.create_category(name="Pai")
        filho = CategoryService.create_category(name="Filho", parent_id=pai.id)

        CategoryService.delete_category(category_id=pai.id)

        db.session.expire_all()
        filho_after = db.session.get(Category, filho.id)
        self.assertIsNotNone(filho_after)
        self.assertIsNone(filho_after.parent_id)

if __name__ == "__main__":
    unittest.main()
