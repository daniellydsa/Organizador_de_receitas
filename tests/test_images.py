import io
import shutil
import unittest
from pathlib import Path
from PIL import Image
from run import app
from app.extensions import db
from app.models.recipe import Recipe
from app.models.step import Step
from app.models.image import RecipeImage, StepImage
from app.services.recipe_service import RecipeService
from app.services.image_service import ImageService

def create_test_image_bytes(format="JPEG", size=(800, 600), color="blue") -> io.BytesIO:
    """Cria uma imagem em memória para testes."""
    stream = io.BytesIO()
    img = Image.new("RGB", size, color=color)
    img.save(stream, format=format)
    stream.seek(0)
    return stream

class FileStorageMock:
    def __init__(self, stream, filename, content_type="image/jpeg"):
        self.stream = stream
        self.filename = filename
        self.content_type = content_type

class ImageTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()

        Recipe.query.delete()
        RecipeImage.query.delete()
        StepImage.query.delete()
        db.session.commit()

        self.upload_dir = Path(self.app.config["UPLOAD_FOLDER"])

    def tearDown(self):
        Recipe.query.delete()
        RecipeImage.query.delete()
        StepImage.query.delete()
        db.session.commit()
        self.app_context.pop()

    def test_reject_corrupt_or_fake_image(self):
        """Validação de magic bytes: rejeitar arquivo falso ou corrompido (§4.6 e §17.3)."""
        fake_stream = io.BytesIO(b"This is not a real image header")
        fake_file = FileStorageMock(fake_stream, "test.jpg")

        recipe = RecipeService.create_recipe({"title": "Receita Teste Imagem"})
        with self.assertRaises(ValueError):
            ImageService.save_recipe_image(recipe.id, fake_file)

    def test_etapa5_acceptance_criteria_upload_cover_steps_persistence(self):
        """
        Critério de conclusão da Etapa 5:
        - Upload de 3 imagens
        - Definir capa
        - Adicionar imagem a um passo
        - Verificar persistência física dos arquivos WebP e Thumbnails
        - Excluir receita logicamente (arquivos devem permanecer preservados)
        - Duplicar receita (arquivos devem ser clonados de forma independente)
        """
        recipe = RecipeService.create_recipe({
            "title": "Bolo de Chocolate Decorado",
            "steps": [{"instructions": "Derreter o chocolate em banho-maria."}]
        })
        recipe_id = recipe.id
        step = recipe.steps[0]

        # 1. Upload de 3 imagens
        img1_file = FileStorageMock(create_test_image_bytes(color="red"), "foto1.jpg")
        img2_file = FileStorageMock(create_test_image_bytes(color="green"), "foto2.png", "image/png")
        img3_file = FileStorageMock(create_test_image_bytes(color="yellow"), "foto3.webp", "image/webp")

        img1 = ImageService.save_recipe_image(recipe_id, img1_file, caption="Foto 1 Vermelha")
        img2 = ImageService.save_recipe_image(recipe_id, img2_file, caption="Foto 2 Verde")
        img3 = ImageService.save_recipe_image(recipe_id, img3_file, caption="Foto 3 Amarela")

        # A primeira imagem deve ser capa automaticamente
        self.assertTrue(img1.is_cover)
        self.assertFalse(img2.is_cover)
        self.assertFalse(img3.is_cover)

        # 2. Definir a terceira imagem como capa
        ImageService.set_cover(recipe_id, img3.id)
        db.session.expire_all()
        img1_reloaded = db.session.get(RecipeImage, img1.id)
        img3_reloaded = db.session.get(RecipeImage, img3.id)
        self.assertFalse(img1_reloaded.is_cover)
        self.assertTrue(img3_reloaded.is_cover)

        # 3. Adicionar imagem a um passo
        step_img_file = FileStorageMock(create_test_image_bytes(color="brown"), "passo1.jpg")
        step_img = ImageService.save_step_image(step.id, step_img_file, caption="Ponto do chocolate")
        self.assertIsNotNone(step_img.id)
        self.assertTrue((self.upload_dir / step_img.file_path).exists())

        # 4. Verificar existência física dos arquivos principais e miniaturas
        path_img1 = self.upload_dir / img1.file_path
        path_img1_thumb = self.upload_dir / img1.thumbnail_path
        self.assertTrue(path_img1.exists())
        self.assertTrue(path_img1_thumb.exists())
        self.assertTrue(path_img1.name.endswith(".webp"))
        self.assertTrue(path_img1_thumb.name.endswith("_thumb.webp"))

        # 5. Duplicar receita -> deve clonar arquivos físicos de forma independente (§5.5)
        cloned = RecipeService.duplicate_recipe(recipe_id, new_title="Bolo de Chocolate (Clonado)")
        self.assertEqual(len(cloned.images), 3)
        self.assertNotEqual(cloned.images[0].file_path, img1.file_path)
        cloned_img_path = self.upload_dir / cloned.images[0].file_path
        self.assertTrue(cloned_img_path.exists())

        # 6. Excluir receita logicamente -> arquivos continuam preservados (§13.1)
        RecipeService.soft_delete(recipe_id)
        self.assertTrue(path_img1.exists())
        self.assertTrue(path_img1_thumb.exists())

        # 7. Excluir imagem individualmente -> arquivo físico é removido com segurança (§4.6)
        ImageService.delete_recipe_image(img1.id)
        self.assertFalse(path_img1.exists())
        self.assertFalse(path_img1_thumb.exists())

        # O arquivo da receita clonada deve continuar existindo!
        self.assertTrue(cloned_img_path.exists())

if __name__ == "__main__":
    unittest.main()
