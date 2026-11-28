import unittest
from run import app
from app.extensions import db
from sqlalchemy import text

class InitialSetupTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

    def tearDown(self):
        self.app_context.pop()

    def test_database_connection_and_foreign_keys(self):
        fk_status = db.session.execute(text("PRAGMA foreign_keys")).scalar()
        self.assertEqual(fk_status, 1, "PRAGMA foreign_keys deve estar ativo (1)")

    def test_homepage_status_code(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Minhas Receitas", response.get_data(as_text=True))

    def test_404_error_page(self):
        response = self.client.get("/pagina-que-nao-existe-xyz")
        self.assertEqual(response.status_code, 404)
        self.assertIn("404", response.get_data(as_text=True))

if __name__ == "__main__":
    unittest.main()
