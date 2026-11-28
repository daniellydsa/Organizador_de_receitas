import os
import unittest
from run import app
from app.extensions import db
from app.models.recipe import Recipe
from app.services.recipe_service import RecipeService
from app.services.backup_service import BackupService

class SettingsAndBackupTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

        # Limpar receitas de teste
        Recipe.query.delete()
        db.session.commit()

    def tearDown(self):
        Recipe.query.delete()
        db.session.commit()
        self.app_context.pop()

    def test_settings_page_renders_successfully(self):
        """Testa se a página de configurações carrega com status 200 e estatísticas."""
        response = self.client.get("/settings/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Configurações", response.data.decode("utf-8"))
        self.assertIn("Backups", response.data.decode("utf-8"))
        self.assertIn("Receitas Ativas", response.data.decode("utf-8"))

    def test_create_and_list_backup(self):
        """Testa criação de backup manual e listagem no disco (§14.1 e §14.3)."""
        # Criar uma receita de teste
        RecipeService.create_recipe({
            "title": "Risoto de Funghi",
            "ingredients": [{"name": "arroz arbóreo", "quantity": 1, "unit": "xícara"}],
            "steps": [{"instructions": "Cozinhe em fogo brando."}]
        })

        filename = BackupService.create_backup(tag="test-backup")
        self.assertTrue(filename.startswith("backup-receitas-test-backup-"))

        backups = BackupService.list_backups()
        filenames = [b["filename"] for b in backups]
        self.assertIn(filename, filenames)

        # Testar download do backup via rota
        dl_response = self.client.get(f"/settings/backup/{filename}/download")
        self.assertEqual(dl_response.status_code, 200)
        self.assertEqual(dl_response.headers.get("Content-Type"), "application/zip")
        dl_response.close()

        # Limpar arquivo de teste
        BackupService.delete_backup(filename)

    def test_system_stats(self):
        """Testa apuração das estatísticas operacionais do sistema (§14.4)."""
        RecipeService.create_recipe({
            "title": "Salada Grega",
            "ingredients": [{"name": "pepino", "quantity": 2, "unit": "unidades"}],
            "steps": [{"instructions": "Pique e misture."}]
        })

        stats = BackupService.get_system_stats()
        self.assertEqual(stats["total_active_recipes"], 1)
        self.assertEqual(stats["total_trashed_recipes"], 0)
        self.assertIn("KB", stats["database_size"])

    def test_delete_backup(self):
        """Testa exclusão de backup."""
        filename = BackupService.create_backup(tag="to-delete")
        self.assertTrue(os.path.exists(BackupService.get_backup_dir() / filename))

        deleted = BackupService.delete_backup(filename)
        self.assertTrue(deleted)
        self.assertFalse(os.path.exists(BackupService.get_backup_dir() / filename))
