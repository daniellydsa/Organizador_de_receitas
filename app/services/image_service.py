import os
import shutil
import uuid
from pathlib import Path
from PIL import Image, ImageOps
from flask import current_app
from app.extensions import db
from app.models.image import RecipeImage, StepImage
from app.models.recipe import Recipe
from app.models.step import Step

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}

def _get_upload_base_dir() -> Path:
    return Path(current_app.config["UPLOAD_FOLDER"]).resolve()

def validate_image_stream(file_stream) -> str:
    """
    Valida o conteúdo real do arquivo por meio de verificação dos dados (magic bytes e Pillow),
    conforme exigido em §4.6 e §17.3. Retorna o formato ('JPEG', 'PNG', 'WEBP').
    """
    try:
        file_stream.seek(0)
        img = Image.open(file_stream)
        img_format = img.format
        if not img_format or img_format.upper() not in ALLOWED_FORMATS:
            raise ValueError(f"Formato de imagem não suportado ({img_format}). Formatos permitidos: JPG, PNG, WEBP.")
        img.verify()
        file_stream.seek(0)
        return img_format.upper()
    except Exception as e:
        file_stream.seek(0)
        raise ValueError(f"Arquivo de imagem inválido ou corrompido: {str(e)}")

def process_and_save(file_stream, target_dir: Path, base_filename: str, generate_thumb: bool = True) -> tuple[str, str | None]:
    """
    Processa e otimiza a imagem utilizando Pillow (§4.6):
    - Corrige rotação EXIF
    - Converte para WebP
    - Redimensiona imagem principal se largura > 1920px (mantendo proporção)
    - Gera miniatura (thumbnail 400x400) para listagens rápidas
    """
    target_dir.mkdir(parents=True, exist_ok=True)

    file_stream.seek(0)
    img = Image.open(file_stream)

    # Corrigir orientação EXIF (ex: fotos tiradas de celular na vertical)
    try:
        img = ImageOps.exif_transpose(img)
    except Exception:
        pass

    # Manter RGBA se tiver transparência, caso contrário converter para RGB
    if img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGBA" if "A" in img.mode else "RGB")

    # Redimensionamento proporcional da imagem principal (max 1920px)
    max_main_width = 1920
    if img.width > max_main_width:
        ratio = max_main_width / float(img.width)
        new_height = int(float(img.height) * ratio)
        main_img = img.resize((max_main_width, new_height), Image.Resampling.LANCZOS)
    else:
        main_img = img.copy()

    main_filename = f"{base_filename}.webp"
    main_file_path = target_dir / main_filename
    main_img.save(main_file_path, "WEBP", quality=85, method=4)

    # Miniatura (§4.6 regra 7)
    thumb_filename = None
    if generate_thumb:
        thumb_img = img.copy()
        thumb_img.thumbnail((400, 400), Image.Resampling.LANCZOS)
        thumb_filename = f"{base_filename}_thumb.webp"
        thumb_file_path = target_dir / thumb_filename
        thumb_img.save(thumb_file_path, "WEBP", quality=80, method=4)

    return main_filename, thumb_filename

class ImageService:
    @staticmethod
    def save_recipe_image(recipe_id: str, file_storage, caption: str = None, is_cover: bool = False) -> RecipeImage:
        recipe = db.session.get(Recipe, recipe_id)
        if not recipe:
            raise ValueError("Receita não encontrada.")

        validate_image_stream(file_storage.stream)

        base_dir = _get_upload_base_dir()
        recipe_dir = base_dir / "recipes" / recipe_id
        img_uuid = str(uuid.uuid4())

        main_filename, thumb_filename = process_and_save(file_storage.stream, recipe_dir, img_uuid, generate_thumb=True)

        rel_main_path = f"recipes/{recipe_id}/{main_filename}"
        rel_thumb_path = f"recipes/{recipe_id}/{thumb_filename}" if thumb_filename else None

        # Se for a primeira imagem da receita ou se is_cover=True, definir como capa
        has_existing_images = len(recipe.images) > 0
        if is_cover or not has_existing_images:
            for existing in recipe.images:
                existing.is_cover = False
            actual_cover = True
        else:
            actual_cover = False

        next_order = len(recipe.images) + 1
        recipe_image = RecipeImage(
            recipe_id=recipe_id,
            file_path=rel_main_path,
            thumbnail_path=rel_thumb_path,
            caption=(caption or "").strip() or None,
            is_cover=actual_cover,
            sort_order=next_order
        )

        db.session.add(recipe_image)
        db.session.commit()
        return recipe_image

    @staticmethod
    def save_step_image(step_id: int, file_storage, caption: str = None) -> StepImage:
        step = db.session.get(Step, step_id)
        if not step:
            raise ValueError("Passo não encontrado.")

        validate_image_stream(file_storage.stream)

        base_dir = _get_upload_base_dir()
        step_dir = base_dir / "steps" / str(step_id)
        img_uuid = str(uuid.uuid4())

        main_filename, _ = process_and_save(file_storage.stream, step_dir, img_uuid, generate_thumb=False)
        rel_path = f"steps/{step_id}/{main_filename}"

        next_order = len(step.images) + 1
        step_image = StepImage(
            step_id=step_id,
            file_path=rel_path,
            caption=(caption or "").strip() or None,
            sort_order=next_order
        )

        db.session.add(step_image)
        db.session.commit()
        return step_image

    @staticmethod
    def set_cover(recipe_id: str, image_id: int) -> bool:
        recipe = db.session.get(Recipe, recipe_id)
        if not recipe:
            raise ValueError("Receita não encontrada.")

        target_img = None
        for img in recipe.images:
            if img.id == image_id:
                img.is_cover = True
                target_img = img
            else:
                img.is_cover = False

        if not target_img:
            raise ValueError("Imagem não encontrada nesta receita.")

        db.session.commit()
        return True

    @staticmethod
    def delete_recipe_image(image_id: int) -> bool:
        img = db.session.get(RecipeImage, image_id)
        if not img:
            raise ValueError("Imagem não encontrada.")

        recipe_id = img.recipe_id
        file_path = img.file_path
        thumb_path = img.thumbnail_path
        was_cover = img.is_cover

        # Excluir registro do banco
        db.session.delete(img)
        db.session.commit()

        # Se era capa, eleger a próxima como capa
        remaining = RecipeImage.query.filter_by(recipe_id=recipe_id).order_by(RecipeImage.sort_order).all()
        if was_cover and remaining:
            remaining[0].is_cover = True
            db.session.commit()

        # Exclusão segura do arquivo físico (§4.6 regra 13):
        # Apenas deletar fisicamente se nenhum outro registro ainda referenciar o arquivo
        base_dir = _get_upload_base_dir()
        other_main = RecipeImage.query.filter(RecipeImage.file_path == file_path).count()
        if other_main == 0:
            full_main_path = base_dir / file_path
            if full_main_path.exists():
                try:
                    full_main_path.unlink()
                except OSError:
                    pass

        if thumb_path:
            other_thumb = RecipeImage.query.filter(RecipeImage.thumbnail_path == thumb_path).count()
            if other_thumb == 0:
                full_thumb_path = base_dir / thumb_path
                if full_thumb_path.exists():
                    try:
                        full_thumb_path.unlink()
                    except OSError:
                        pass

        return True

    @staticmethod
    def delete_step_image(step_image_id: int) -> bool:
        step_img = db.session.get(StepImage, step_image_id)
        if not step_img:
            raise ValueError("Imagem do passo não encontrada.")

        file_path = step_img.file_path
        db.session.delete(step_img)
        db.session.commit()

        base_dir = _get_upload_base_dir()
        other_refs = StepImage.query.filter(StepImage.file_path == file_path).count()
        if other_refs == 0:
            full_path = base_dir / file_path
            if full_path.exists():
                try:
                    full_path.unlink()
                except OSError:
                    pass

        return True

    @staticmethod
    def duplicate_recipe_images(original_recipe_id: str, new_recipe_id: str):
        """
        Clona fisicamente as imagens de uma receita para a nova receita duplicada (§5.5).
        Cria arquivos físicos independentes no disco.
        """
        original_images = RecipeImage.query.filter_by(recipe_id=original_recipe_id).order_by(RecipeImage.sort_order).all()
        if not original_images:
            return

        base_dir = _get_upload_base_dir()
        target_dir = base_dir / "recipes" / new_recipe_id
        target_dir.mkdir(parents=True, exist_ok=True)

        for img in original_images:
            orig_main = base_dir / img.file_path
            if not orig_main.exists():
                continue

            new_uuid = str(uuid.uuid4())
            new_main_filename = f"{new_uuid}.webp"
            new_main_path = target_dir / new_main_filename
            shutil.copy2(orig_main, new_main_path)

            rel_main_path = f"recipes/{new_recipe_id}/{new_main_filename}"

            rel_thumb_path = None
            if img.thumbnail_path:
                orig_thumb = base_dir / img.thumbnail_path
                if orig_thumb.exists():
                    new_thumb_filename = f"{new_uuid}_thumb.webp"
                    new_thumb_path = target_dir / new_thumb_filename
                    shutil.copy2(orig_thumb, new_thumb_path)
                    rel_thumb_path = f"recipes/{new_recipe_id}/{new_thumb_filename}"

            cloned_img = RecipeImage(
                recipe_id=new_recipe_id,
                file_path=rel_main_path,
                thumbnail_path=rel_thumb_path,
                caption=img.caption,
                is_cover=img.is_cover,
                sort_order=img.sort_order
            )
            db.session.add(cloned_img)

        db.session.commit()

    @staticmethod
    def remove_recipe_directory(recipe_id: str):
        """Remove a pasta física da receita permanentemente (§13.3)."""
        base_dir = _get_upload_base_dir()
        recipe_dir = base_dir / "recipes" / recipe_id
        if recipe_dir.exists():
            shutil.rmtree(recipe_dir, ignore_errors=True)
