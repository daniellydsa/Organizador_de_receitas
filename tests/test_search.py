import unittest
from run import app
from app.extensions import db
from app.models.recipe import Recipe
from app.models.category import Category
from app.models.tag import Tag
from app.services.recipe_service import RecipeService
from app.services.category_service import CategoryService
from app.services.tag_service import TagService
from app.services.search_service import SearchService

class SearchTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

        Recipe.query.delete()
        Category.query.delete()
        Tag.query.delete()
        db.session.commit()

        # Popular 10+ receitas para teste abrangente
        self.cat_doces = CategoryService.create_category("Doces")
        self.cat_bolos = CategoryService.create_category("Bolos", parent_id=self.cat_doces.id)
        self.cat_salgados = CategoryService.create_category("Salgados")

        self.tag_facil = TagService.create_tag("Fácil", color="#28a745")
        self.tag_rapida = TagService.create_tag("Rápida", color="#17a2b8")
        self.tag_forno = TagService.create_tag("Forno", color="#d63384")

        # Receita 1: Bolo de Cenoura (Doces > Bolos, Fácil, Forno)
        # Título tem "Cenoura", ingrediente tem "Chocolate em pó"
        self.r1 = RecipeService.create_recipe({
            "title": "Bolo de Cenoura Fofinho",
            "category_id": self.cat_bolos.id,
            "difficulty": "facil",
            "status": "aprovada",
            "favorite": True,
            "prep_minutes": 20,
            "cook_minutes": 40,
            "tags": [self.tag_facil.id, self.tag_forno.id],
            "ingredients": [
                {"name": "Cenoura", "quantity": 3},
                {"name": "Chocolate em pó", "group_name": "Cobertura", "quantity": 2}
            ],
            "steps": [{"instructions": "Bater no liquidificador."}],
            "tips": [{"content": "Use cenouras frescas e médias."}]
        })

        # Receita 2: Torta de Frango com Batata (Salgados, Rápida)
        self.r2 = RecipeService.create_recipe({
            "title": "Torta Cremosa",
            "category_id": self.cat_salgados.id,
            "difficulty": "medio",
            "status": "testada",
            "favorite": False,
            "prep_minutes": 30,
            "cook_minutes": 50,
            "tags": [self.tag_rapida.id],
            "ingredients": [
                {"name": "Frango desfiado", "quantity": 500},
                {"name": "Batata cozida", "quantity": 3},
                {"name": "Creme de leite", "quantity": 1}
            ],
            "steps": [{"instructions": "Misturar o frango com a batata."}]
        })

        # Receita 3: Pudim de Leite (Doces, Fácil)
        self.r3 = RecipeService.create_recipe({
            "title": "Pudim de Leite Condensado",
            "category_id": self.cat_doces.id,
            "difficulty": "facil",
            "status": "aprovada",
            "favorite": True,
            "prep_minutes": 15,
            "cook_minutes": 60,
            "tags": [self.tag_facil.id],
            "ingredients": [{"name": "Leite condensado", "quantity": 1}],
            "tips": [{"content": "Cubra com papel alumínio para não queimar."}]
        })

        # Receita 4 a 11 para completar 11 receitas
        for i in range(4, 12):
            RecipeService.create_recipe({
                "title": f"Receita Teste {i}",
                "category_id": self.cat_salgados.id,
                "difficulty": "medio",
                "status": "nao_testada",
                "ingredients": [{"name": f"Ingrediente Genérico {i}"}]
            })

    def tearDown(self):
        Recipe.query.delete()
        Category.query.delete()
        Tag.query.delete()
        db.session.commit()
        self.app_context.pop()

    def test_search_by_single_term(self):
        """Encontrar por termo no título e por ingrediente."""
        # 'cenoura' -> deve achar Bolo de Cenoura
        results = SearchService.search_recipes(q="cenoura").items
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].id, self.r1.id)

        # 'frango' -> está apenas nos ingredientes da Torta Cremosa, título não tem 'frango'
        results_ing = SearchService.search_recipes(q="frango").items
        self.assertEqual(len(results_ing), 1)
        self.assertEqual(results_ing[0].id, self.r2.id)

    def test_search_multiple_words_different_fields(self):
        """
        Critério §8.2: 'chocolate cenoura' encontra receitas que contenham ambos os termos,
        mesmo que um esteja no título e o outro nos ingredientes.
        """
        results = SearchService.search_recipes(q="chocolate cenoura").items
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].id, self.r1.id)

    def test_search_case_and_accent_insensitive(self):
        """Busca sem diferenciar acentos e maiúsculas (§8.3)."""
        results_sem_acento = SearchService.search_recipes(q="facil").items
        # Deve encontrar receitas que têm a tag 'Fácil'
        titles = [r.title for r in results_sem_acento]
        self.assertIn("Bolo de Cenoura Fofinho", titles)
        self.assertIn("Pudim de Leite Condensado", titles)

    def test_search_by_tips_and_steps(self):
        """Busca encontra palavras nas dicas e instruções de preparo (§8.1)."""
        results_dica = SearchService.search_recipes(q="frescas").items
        self.assertEqual(len(results_dica), 1)
        self.assertEqual(results_dica[0].id, self.r1.id)

        results_passo = SearchService.search_recipes(q="liquidificador").items
        self.assertEqual(len(results_passo), 1)
        self.assertEqual(results_passo[0].id, self.r1.id)

    def test_filter_by_multiple_ingredients_all_vs_any(self):
        """Filtro específico de ingredientes com modos ALL e ANY (§8.4)."""
        # Modo ALL: frango E batata
        res_all = SearchService.search_recipes(
            ingredient_names=["frango", "batata"],
            ingredient_mode="all"
        ).items
        self.assertEqual(len(res_all), 1)
        self.assertEqual(res_all[0].id, self.r2.id)

        # Modo ALL: frango E cenoura -> nenhuma tem ambos
        res_none = SearchService.search_recipes(
            ingredient_names=["frango", "cenoura"],
            ingredient_mode="all"
        ).items
        self.assertEqual(len(res_none), 0)

        # Modo ANY: frango OU cenoura -> deve trazer r1 e r2
        res_any = SearchService.search_recipes(
            ingredient_names=["frango", "cenoura"],
            ingredient_mode="any"
        ).items
        self.assertEqual(len(res_any), 2)

    def test_combined_filters(self):
        """Combinar Categoria + Tag + Status + Favoritas (§8.5)."""
        res = SearchService.search_recipes(
            category_id=self.cat_doces.id,  # Deve incluir subcategoria Bolos
            tag_ids=[self.tag_facil.id],
            status="aprovada",
            favorite=True
        ).items
        titles = {r.title for r in res}
        self.assertIn("Bolo de Cenoura Fofinho", titles)
        self.assertIn("Pudim de Leite Condensado", titles)

    def test_sort_options(self):
        """Opções de ordenação (§8.6)."""
        res_az = SearchService.search_recipes(sort_by="az").items
        self.assertTrue(res_az[0].title <= res_az[-1].title)

        res_za = SearchService.search_recipes(sort_by="za").items
        self.assertTrue(res_za[0].title >= res_za[-1].title)

        res_fav = SearchService.search_recipes(sort_by="favorite").items
        self.assertTrue(res_fav[0].favorite)

    def test_pagination(self):
        """Paginação com tamanho customizado (§8.7)."""
        page1 = SearchService.search_recipes(page=1, per_page=5)
        self.assertEqual(len(page1.items), 5)
        self.assertEqual(page1.total, 11)
        self.assertEqual(page1.pages, 3)

    def test_api_search_endpoint(self):
        """Endpoint JSON oficial GET /api/search (§15.7)."""
        resp = self.client.get("/api/search?q=cenoura")
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertEqual(data["total"], 1)
        self.assertEqual(data["items"][0]["title"], "Bolo de Cenoura Fofinho")

if __name__ == "__main__":
    unittest.main()
