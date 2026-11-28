import os
import io
import json
import zipfile
import shutil
from datetime import datetime, timezone
from pathlib import Path
from flask import current_app
from app.extensions import db
from app.models.recipe import Recipe
from app.models.category import Category
from app.models.tag import Tag
from app.models.ingredient import Ingredient
from app.models.step import Step
from app.models.tip import Tip
from app.models.image import RecipeImage, StepImage

class ExportService:
    @staticmethod
    def export_recipe_json(recipe: Recipe) -> dict:
        """Gera dicionário JSON no formato oficial do esquema 1.0 (§11.3)."""
        ingredients_list = []
        for ing in recipe.ingredients:
            ingredients_list.append({
                "group": ing.group_name,
                "quantity": ing.quantity,
                "unit": ing.unit,
                "name": ing.name,
                "notes": ing.notes or ""
            })

        steps_list = []
        for stp in recipe.steps:
            steps_list.append({
                "order": stp.sort_order,
                "title": stp.title,
                "text": stp.instructions,
                "duration_minutes": stp.duration_minutes,
                "temperature": stp.temperature,
                "temperature_unit": stp.temperature_unit or "C"
            })

        tips_list = []
        for tp in recipe.tips:
            tips_list.append({
                "type": tp.type or "dica",
                "text": tp.content
            })

        subrecipes_list = []
        for sub in recipe.active_subrecipes:
            subrecipes_list.append({
                "id": sub.id,
                "title": sub.title
            })

        images_list = []
        for img in recipe.images:
            images_list.append({
                "file_path": img.file_path,
                "caption": img.caption,
                "is_cover": img.is_cover,
                "sort_order": img.sort_order
            })

        return {
            "schema_version": "1.0",
            "title": recipe.title,
            "description": recipe.description or "",
            "category": recipe.category.name if recipe.category else None,
            "tags": [t.name for t in recipe.tags],
            "favorite": recipe.favorite,
            "status": recipe.status,
            "yield": {
                "quantity": recipe.yield_quantity,
                "unit": recipe.yield_unit
            },
            "times": {
                "prep_minutes": recipe.prep_minutes or 0,
                "cook_minutes": recipe.cook_minutes or 0,
                "rest_minutes": recipe.rest_minutes or 0
            },
            "difficulty": recipe.difficulty,
            "ingredients": ingredients_list,
            "steps": steps_list,
            "tips": tips_list,
            "images": images_list,
            "source": {
                "type": recipe.source_type or "personal",
                "url": recipe.source_url,
                "author": recipe.source_author
            },
            "subrecipes": subrecipes_list
        }

    @staticmethod
    def export_recipe_markdown(recipe: Recipe) -> str:
        """Gera representação textual estruturada em Markdown (§11.5)."""
        lines = [f"# {recipe.title}", ""]

        if recipe.description:
            lines.extend(["## Descrição", recipe.description, ""])

        if recipe.category:
            lines.extend(["## Categoria", recipe.category.name, ""])

        if recipe.tags:
            lines.extend(["## Tags", ", ".join(t.name for t in recipe.tags), ""])

        if recipe.yield_quantity:
            lines.extend(["## Rendimento", f"{recipe.yield_quantity} {recipe.yield_unit or 'porções'}", ""])

        if recipe.prep_minutes:
            lines.extend(["## Tempo de preparo", f"{recipe.prep_minutes} minutos", ""])

        if recipe.cook_minutes:
            lines.extend(["## Tempo de cozimento", f"{recipe.cook_minutes} minutos", ""])

        # Ingredientes agrupados
        lines.append("## Ingredientes")
        current_group = None
        for ing in recipe.ingredients:
            if ing.group_name and ing.group_name != current_group:
                current_group = ing.group_name
                lines.extend(["", f"### {current_group}"])
            
            parts = []
            if ing.quantity is not None:
                qty = int(ing.quantity) if ing.quantity.is_integer() else ing.quantity
                parts.append(str(qty))
            if ing.unit:
                parts.append(ing.unit)
            parts.append(ing.name)
            if ing.notes:
                parts.append(f"({ing.notes})")
            
            lines.append(f"- {' '.join(parts)}")

        lines.append("")

        # Passos
        lines.append("## Modo de Preparo")
        for idx, stp in enumerate(recipe.steps, start=1):
            title_part = f"### {idx}. {stp.title}" if stp.title else f"### Passo {idx}"
            lines.extend(["", title_part, stp.instructions])

        lines.append("")

        # Dicas
        if recipe.tips:
            lines.append("## Dicas")
            for tp in recipe.tips:
                lines.append(f"- {tp.content}")
            lines.append("")

        if recipe.source_type or recipe.source_author or recipe.source_url:
            lines.append("## Fonte")
            src = []
            if recipe.source_type: src.append(recipe.source_type)
            if recipe.source_author: src.append(f"Autor: {recipe.source_author}")
            if recipe.source_url: src.append(recipe.source_url)
            lines.extend([" &bull; ".join(src), ""])

        return "\n".join(lines)

    @staticmethod
    def export_recipe_zip(recipe: Recipe) -> io.BytesIO:
        """Exporta receita individual em ZIP com JSON, Markdown e imagens físicas (§12.1)."""
        buffer = io.BytesIO()
        base_upload = Path(current_app.config["UPLOAD_FOLDER"])

        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            # JSON
            json_bytes = json.dumps(ExportService.export_recipe_json(recipe), indent=2, ensure_ascii=False).encode("utf-8")
            zf.writestr("recipe.json", json_bytes)

            # Markdown
            md_bytes = ExportService.export_recipe_markdown(recipe).encode("utf-8")
            zf.writestr("recipe.md", md_bytes)

            # Imagens
            for img in recipe.images:
                fpath = base_upload / img.file_path
                if fpath.exists():
                    zf.write(fpath, arcname=f"images/{fpath.name}")

        buffer.seek(0)
        return buffer

    @staticmethod
    def export_library_zip() -> io.BytesIO:
        """Gera pacote de backup completo da biblioteca (§12.2)."""
        buffer = io.BytesIO()
        base_upload = Path(current_app.config["UPLOAD_FOLDER"])

        all_recipes = Recipe.query.filter(Recipe.deleted_at.is_(None)).all()
        all_categories = Category.query.all()
        all_tags = Tag.query.all()

        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            # 1. Manifest
            manifest = {
                "schema_version": "1.0",
                "exported_at": datetime.now(timezone.utc).isoformat(),
                "total_recipes": len(all_recipes),
                "total_categories": len(all_categories),
                "total_tags": len(all_tags)
            }
            zf.writestr("manifest.json", json.dumps(manifest, indent=2).encode("utf-8"))

            # 2. Categorias
            cats_data = []
            for c in all_categories:
                cats_data.append({
                    "id": c.id,
                    "parent_id": c.parent_id,
                    "name": c.name,
                    "description": c.description,
                    "sort_order": c.sort_order
                })
            zf.writestr("categories.json", json.dumps(cats_data, indent=2, ensure_ascii=False).encode("utf-8"))

            # 3. Tags
            tags_data = []
            for t in all_tags:
                tags_data.append({
                    "id": t.id,
                    "name": t.name,
                    "normalized_name": t.normalized_name,
                    "color": t.color
                })
            zf.writestr("tags.json", json.dumps(tags_data, indent=2, ensure_ascii=False).encode("utf-8"))

            # 4. Database.json (todas as receitas estruturadas)
            recipes_data = []
            for r in all_recipes:
                r_json = ExportService.export_recipe_json(r)
                r_json["id"] = r.id
                r_json["parent_recipe_id"] = r.parent_recipe_id
                r_json["category_id"] = r.category_id
                r_json["created_at"] = r.created_at.isoformat() if r.created_at else None
                r_json["updated_at"] = r.updated_at.isoformat() if r.updated_at else None
                recipes_data.append(r_json)

            zf.writestr("database.json", json.dumps(recipes_data, indent=2, ensure_ascii=False).encode("utf-8"))

            # 5. Imagens físicas
            if base_upload.exists():
                for root, dirs, files in os.walk(base_upload):
                    for file in files:
                        full_path = Path(root) / file
                        rel_path = full_path.relative_to(base_upload)
                        zf.write(full_path, arcname=f"images/{rel_path}")

        buffer.seek(0)
        return buffer

    @staticmethod
    def restore_library_zip(zip_file_stream) -> dict:
        """
        Restaura biblioteca completa a partir do pacote ZIP exportado (§12.3).
        Cria backup de segurança antes de restaurar.
        """
        base_upload = Path(current_app.config["UPLOAD_FOLDER"])
        backup_folder = Path(current_app.config["BACKUP_FOLDER"])
        backup_folder.mkdir(parents=True, exist_ok=True)

        # 1. Backup de segurança antes de substituir (§12.3)
        safety_buf = ExportService.export_library_zip()
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        safety_path = backup_folder / f"pre_restore_safety_{timestamp}.zip"
        with open(safety_path, "wb") as f:
            f.write(safety_buf.getbuffer())

        # 2. Ler e validar ZIP
        zip_file_stream.seek(0)
        try:
            with zipfile.ZipFile(zip_file_stream, "r") as zf:
                namelist = zf.namelist()
                if "manifest.json" not in namelist or "database.json" not in namelist:
                    raise ValueError("Arquivo de backup inválido: manifest.json ou database.json ausente.")

                manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
                recipes_data = json.loads(zf.read("database.json").decode("utf-8"))
                categories_data = json.loads(zf.read("categories.json").decode("utf-8")) if "categories.json" in namelist else []
                tags_data = json.loads(zf.read("tags.json").decode("utf-8")) if "tags.json" in namelist else []

                # Transação no banco de dados
                # Limpar tabelas existentes
                RecipeImage.query.delete()
                StepImage.query.delete()
                Ingredient.query.delete()
                Step.query.delete()
                Tip.query.delete()
                Recipe.query.delete()
                Category.query.delete()
                Tag.query.delete()
                db.session.flush()

                # Restaurar categorias
                cat_map = {}
                for c in categories_data:
                    cat = Category(
                        id=c["id"],
                        parent_id=c.get("parent_id"),
                        name=c["name"],
                        description=c.get("description"),
                        sort_order=c.get("sort_order", 0)
                    )
                    db.session.add(cat)
                    cat_map[c["id"]] = cat
                db.session.flush()

                # Restaurar tags
                tag_map = {}
                for t in tags_data:
                    tag = Tag(
                        id=t["id"],
                        name=t["name"],
                        normalized_name=t["normalized_name"],
                        color=t.get("color")
                    )
                    db.session.add(tag)
                    tag_map[t["id"]] = tag
                db.session.flush()

                # Restaurar receitas (Passo 1: dados gerais)
                for r in recipes_data:
                    recipe = Recipe(
                        id=r["id"],
                        parent_recipe_id=r.get("parent_recipe_id"),
                        title=r["title"],
                        description=r.get("description"),
                        category_id=r.get("category_id"),
                        yield_quantity=r.get("yield", {}).get("quantity") if isinstance(r.get("yield"), dict) else None,
                        yield_unit=r.get("yield", {}).get("unit") if isinstance(r.get("yield"), dict) else None,
                        prep_minutes=r.get("times", {}).get("prep_minutes") if isinstance(r.get("times"), dict) else None,
                        cook_minutes=r.get("times", {}).get("cook_minutes") if isinstance(r.get("times"), dict) else None,
                        rest_minutes=r.get("times", {}).get("rest_minutes") if isinstance(r.get("times"), dict) else None,
                        difficulty=r.get("difficulty"),
                        status=r.get("status", "nao_testada"),
                        favorite=bool(r.get("favorite", False)),
                        source_type=r.get("source", {}).get("type") if isinstance(r.get("source"), dict) else None,
                        source_url=r.get("source", {}).get("url") if isinstance(r.get("source"), dict) else None,
                        source_author=r.get("source", {}).get("author") if isinstance(r.get("source"), dict) else None,
                        created_at=datetime.fromisoformat(r["created_at"]) if r.get("created_at") else datetime.now(timezone.utc),
                        updated_at=datetime.fromisoformat(r["updated_at"]) if r.get("updated_at") else datetime.now(timezone.utc)
                    )
                    db.session.add(recipe)
                    db.session.flush()

                    # Ingredientes
                    for idx, ing in enumerate(r.get("ingredients", []), start=1):
                        db.session.add(Ingredient(
                            recipe_id=recipe.id,
                            group_name=ing.get("group"),
                            quantity=ing.get("quantity"),
                            unit=ing.get("unit"),
                            name=ing["name"],
                            notes=ing.get("notes"),
                            sort_order=idx
                        ))

                    # Passos
                    for idx, stp in enumerate(r.get("steps", []), start=1):
                        db.session.add(Step(
                            recipe_id=recipe.id,
                            title=stp.get("title"),
                            instructions=stp["text"],
                            duration_minutes=stp.get("duration_minutes"),
                            temperature=stp.get("temperature"),
                            temperature_unit=stp.get("temperature_unit", "C"),
                            sort_order=idx
                        ))

                    # Dicas
                    for idx, tp in enumerate(r.get("tips", []), start=1):
                        db.session.add(Tip(
                            recipe_id=recipe.id,
                            type=tp.get("type", "dica"),
                            content=tp["text"],
                            sort_order=idx
                        ))

                    # Tags
                    tag_names = r.get("tags", [])
                    matched_tags = Tag.query.filter(Tag.name.in_(tag_names)).all()
                    recipe.tags = matched_tags

                    # Imagens do banco
                    for img in r.get("images", []):
                        db.session.add(RecipeImage(
                            recipe_id=recipe.id,
                            file_path=img["file_path"],
                            caption=img.get("caption"),
                            is_cover=bool(img.get("is_cover", False)),
                            sort_order=img.get("sort_order", 0)
                        ))

                db.session.commit()

                # Extrair imagens físicas
                for item in namelist:
                    if item.startswith("images/") and not item.endswith("/"):
                        rel_dest = item[len("images/"):]
                        dest_path = base_upload / rel_dest
                        dest_path.parent.mkdir(parents=True, exist_ok=True)
                        with open(dest_path, "wb") as df:
                            df.write(zf.read(item))

                return {
                    "status": "success",
                    "restored_recipes": len(recipes_data),
                    "restored_categories": len(categories_data),
                    "restored_tags": len(tags_data),
                    "safety_backup": safety_path.name
                }
        except Exception as e:
            db.session.rollback()
            raise ValueError(f"Falha ao restaurar backup: {str(e)}")
