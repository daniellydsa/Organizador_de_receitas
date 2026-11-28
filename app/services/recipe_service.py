import uuid
import unicodedata
from datetime import datetime, timezone
from app.extensions import db
from app.models.recipe import Recipe
from app.models.ingredient import Ingredient
from app.models.step import Step
from app.models.tip import Tip

def normalize_text(text: str) -> str:
    """Normaliza texto removendo acentos e convertendo para minúsculas (§8.3)."""
    if not text:
        return ""
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(c for c in nfkd if not unicodedata.combining(c)).lower().strip()

def _parse_float(value):
    if value is None or value == "":
        return None
    try:
        if isinstance(value, str):
            value = value.replace(",", ".")
        return float(value)
    except (ValueError, TypeError):
        return None

def _parse_int(value):
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (ValueError, TypeError):
        return None

class RecipeService:
    @staticmethod
    def get_descendant_ids(recipe_id: str) -> set:
        """Retorna todos os IDs de subreceitas descendentes recursivamente para impedir ciclos (§5.2)."""
        descendants = set()
        to_check = [recipe_id]
        while to_check:
            curr_id = to_check.pop()
            children = Recipe.query.filter(Recipe.parent_recipe_id == curr_id).all()
            for child in children:
                if child.id not in descendants:
                    descendants.add(child.id)
                    to_check.append(child.id)
        return descendants

    @staticmethod
    def get_by_id(recipe_id: str, include_deleted: bool = False):
        query = Recipe.query.filter(Recipe.id == recipe_id)
        if not include_deleted:
            query = query.filter(Recipe.deleted_at.is_(None))
        return query.first()

    @staticmethod
    def list_all(
        category_id=None,
        status=None,
        favorite=None,
        search_query=None,
        sort_by="recent",
        page=1,
        per_page=20
    ):
        query = Recipe.query.filter(Recipe.deleted_at.is_(None))

        if category_id:
            query = query.filter(Recipe.category_id == category_id)

        if status:
            query = query.filter(Recipe.status == status)

        if favorite is not None:
            is_fav = favorite in [True, "true", "1", 1]
            if is_fav:
                query = query.filter(Recipe.favorite.is_(True))

        if search_query:
            norm_q = f"%{normalize_text(search_query)}%"
            raw_q = f"%{search_query.strip()}%"
            query = query.filter(
                (Recipe.title.ilike(raw_q)) |
                (Recipe.description.ilike(raw_q))
            )

        # Ordenações (§8.6)
        if sort_by == "az":
            query = query.order_by(Recipe.title.asc())
        elif sort_by == "za":
            query = query.order_by(Recipe.title.desc())
        elif sort_by == "oldest":
            query = query.order_by(Recipe.created_at.asc())
        elif sort_by == "updated":
            query = query.order_by(Recipe.updated_at.desc())
        elif sort_by == "shortest_time":
            query = query.order_by((Recipe.prep_minutes + Recipe.cook_minutes).asc())
        elif sort_by == "longest_time":
            query = query.order_by((Recipe.prep_minutes + Recipe.cook_minutes).desc())
        elif sort_by == "favorite":
            query = query.order_by(Recipe.favorite.desc(), Recipe.created_at.desc())
        else:  # 'recent' padrão
            query = query.order_by(Recipe.created_at.desc())

        return query.paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def create_recipe(data: dict) -> Recipe:
        title = (data.get("title") or "").strip()
        if not title:
            raise ValueError("O título da receita é obrigatório.")

        parent_id = data.get("parent_recipe_id") or None
        if parent_id:
            parent = RecipeService.get_by_id(parent_id)
            if not parent:
                raise ValueError("Receita principal informada não foi encontrada.")

        recipe = Recipe(
            id=str(uuid.uuid4()),
            title=title,
            description=(data.get("description") or "").strip() or None,
            category_id=_parse_int(data.get("category_id")),
            parent_recipe_id=parent_id,
            yield_quantity=_parse_float(data.get("yield_quantity")),
            yield_unit=(data.get("yield_unit") or "").strip() or None,
            prep_minutes=_parse_int(data.get("prep_minutes")),
            cook_minutes=_parse_int(data.get("cook_minutes")),
            rest_minutes=_parse_int(data.get("rest_minutes")),
            difficulty=data.get("difficulty") or None,
            status=data.get("status") or "nao_testada",
            favorite=bool(data.get("favorite", False)),
            source_type=data.get("source_type") or None,
            source_url=data.get("source_url") or None,
            source_author=data.get("source_author") or None,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )

        db.session.add(recipe)
        db.session.flush()

        # Ingredientes
        ingredients_data = data.get("ingredients", [])
        for order, ing in enumerate(ingredients_data, start=1):
            name = (ing.get("name") or "").strip()
            if not name:
                continue
            ingredient = Ingredient(
                recipe_id=recipe.id,
                group_name=(ing.get("group_name") or "").strip() or None,
                quantity=_parse_float(ing.get("quantity")),
                unit=(ing.get("unit") or "").strip() or None,
                name=name,
                normalized_name=normalize_text(name),
                notes=(ing.get("notes") or "").strip() or None,
                sort_order=order,
            )
            db.session.add(ingredient)

        # Passos
        steps_data = data.get("steps", [])
        for order, stp in enumerate(steps_data, start=1):
            instructions = (stp.get("instructions") or "").strip()
            if not instructions:
                continue
            step = Step(
                recipe_id=recipe.id,
                title=(stp.get("title") or "").strip() or None,
                instructions=instructions,
                duration_minutes=_parse_int(stp.get("duration_minutes")),
                temperature=_parse_float(stp.get("temperature")),
                temperature_unit=(stp.get("temperature_unit") or "C").strip(),
                notes=(stp.get("notes") or "").strip() or None,
                sort_order=order,
            )
            db.session.add(step)

        # Dicas
        tips_data = data.get("tips", [])
        for order, tp in enumerate(tips_data, start=1):
            content = (tp.get("content") or "").strip()
            if not content:
                continue
            tip = Tip(
                recipe_id=recipe.id,
                type=(tp.get("type") or "dica").strip(),
                content=content,
                sort_order=order,
            )
            db.session.add(tip)

        # Tags (§7)
        if "tags" in data:
            from app.services.tag_service import TagService
            TagService.sync_recipe_tags(recipe, data.get("tags", []))

        db.session.commit()
        return recipe

    @staticmethod
    def update_recipe(recipe: Recipe, data: dict) -> Recipe:
        title = (data.get("title") or "").strip()
        if not title:
            raise ValueError("O título da receita é obrigatório.")

        # Validação anti-ciclo para parent_recipe_id (§5.2)
        if "parent_recipe_id" in data:
            new_parent_id = data.get("parent_recipe_id") or None
            if new_parent_id:
                if new_parent_id == recipe.id:
                    raise ValueError("Uma receita não pode ser subreceita de si mesma.")
                descendants = RecipeService.get_descendant_ids(recipe.id)
                if new_parent_id in descendants:
                    raise ValueError("Relacionamento circular detectado: a receita pai não pode ser uma de suas próprias subreceitas.")
            recipe.parent_recipe_id = new_parent_id

        recipe.title = title
        recipe.description = (data.get("description") or "").strip() or None
        recipe.category_id = _parse_int(data.get("category_id"))
        recipe.yield_quantity = _parse_float(data.get("yield_quantity"))
        recipe.yield_unit = (data.get("yield_unit") or "").strip() or None
        recipe.prep_minutes = _parse_int(data.get("prep_minutes"))
        recipe.cook_minutes = _parse_int(data.get("cook_minutes"))
        recipe.rest_minutes = _parse_int(data.get("rest_minutes"))
        recipe.difficulty = data.get("difficulty") or None
        recipe.status = data.get("status") or "nao_testada"
        recipe.favorite = bool(data.get("favorite", False))
        recipe.source_type = data.get("source_type") or None
        recipe.source_url = data.get("source_url") or None
        recipe.source_author = data.get("source_author") or None
        recipe.updated_at = datetime.now(timezone.utc)

        # Atualização atômica de Ingredientes
        if "ingredients" in data:
            Ingredient.query.filter(Ingredient.recipe_id == recipe.id).delete()
            for order, ing in enumerate(data.get("ingredients", []), start=1):
                name = (ing.get("name") or "").strip()
                if not name:
                    continue
                ingredient = Ingredient(
                    recipe_id=recipe.id,
                    group_name=(ing.get("group_name") or "").strip() or None,
                    quantity=_parse_float(ing.get("quantity")),
                    unit=(ing.get("unit") or "").strip() or None,
                    name=name,
                    normalized_name=normalize_text(name),
                    notes=(ing.get("notes") or "").strip() or None,
                    sort_order=order,
                )
                db.session.add(ingredient)

        # Atualização atômica de Passos
        if "steps" in data:
            Step.query.filter(Step.recipe_id == recipe.id).delete()
            for order, stp in enumerate(data.get("steps", []), start=1):
                instructions = (stp.get("instructions") or "").strip()
                if not instructions:
                    continue
                step = Step(
                    recipe_id=recipe.id,
                    title=(stp.get("title") or "").strip() or None,
                    instructions=instructions,
                    duration_minutes=_parse_int(stp.get("duration_minutes")),
                    temperature=_parse_float(stp.get("temperature")),
                    temperature_unit=(stp.get("temperature_unit") or "C").strip(),
                    notes=(stp.get("notes") or "").strip() or None,
                    sort_order=order,
                )
                db.session.add(step)

        # Atualização atômica de Dicas
        if "tips" in data:
            Tip.query.filter(Tip.recipe_id == recipe.id).delete()
            for order, tp in enumerate(data.get("tips", []), start=1):
                content = (tp.get("content") or "").strip()
                if not content:
                    continue
                tip = Tip(
                    recipe_id=recipe.id,
                    type=(tp.get("type") or "dica").strip(),
                    content=content,
                    sort_order=order,
                )
                db.session.add(tip)

        # Tags (§7)
        if "tags" in data:
            from app.services.tag_service import TagService
            TagService.sync_recipe_tags(recipe, data.get("tags", []))

        db.session.commit()
        return recipe

    @staticmethod
    def toggle_favorite(recipe_id: str) -> bool:
        recipe = RecipeService.get_by_id(recipe_id)
        if not recipe:
            raise ValueError("Receita não encontrada.")
        recipe.favorite = not recipe.favorite
        recipe.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return recipe.favorite

    @staticmethod
    def create_subrecipe(parent_id: str, data: dict) -> Recipe:
        """Cria uma subreceita associada a uma receita principal (§5.4)."""
        parent = RecipeService.get_by_id(parent_id)
        if not parent:
            raise ValueError("Receita principal não encontrada.")

        data_copy = dict(data)
        data_copy["parent_recipe_id"] = parent.id
        return RecipeService.create_recipe(data_copy)

    @staticmethod
    def unlink_subrecipe(recipe_id: str) -> Recipe:
        """Transforma uma subreceita em receita independente (§5.6)."""
        recipe = RecipeService.get_by_id(recipe_id)
        if not recipe:
            raise ValueError("Receita não encontrada.")

        recipe.parent_recipe_id = None
        recipe.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return recipe

    @staticmethod
    def duplicate_recipe(recipe_id: str, new_title: str = None, make_subrecipe_of: str = None) -> Recipe:
        """
        Duplica uma receita criando cópias profundas e independentes de ingredientes,
        passos, dicas, categoria e tags (§5.5).
        """
        original = RecipeService.get_by_id(recipe_id)
        if not original:
            raise ValueError("Receita original não encontrada.")

        # Título da cópia
        title = (new_title or "").strip() or f"{original.title} (Cópia)"

        # Validar destino hierárquico
        parent_id = None
        if make_subrecipe_of:
            parent = RecipeService.get_by_id(make_subrecipe_of)
            if not parent:
                raise ValueError("Receita principal indicada para a cópia não foi encontrada.")
            parent_id = parent.id

        # Criar nova receita com novo UUID
        cloned_recipe = Recipe(
            id=str(uuid.uuid4()),
            title=title,
            description=original.description,
            category_id=original.category_id,
            parent_recipe_id=parent_id,
            yield_quantity=original.yield_quantity,
            yield_unit=original.yield_unit,
            prep_minutes=original.prep_minutes,
            cook_minutes=original.cook_minutes,
            rest_minutes=original.rest_minutes,
            difficulty=original.difficulty,
            status=original.status,
            favorite=False,  # Não copiar status de favorita por padrão
            source_type=original.source_type,
            source_url=original.source_url,
            source_author=original.source_author,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
            deleted_at=None  # Regra §5.5: não copiar status de exclusão
        )

        db.session.add(cloned_recipe)
        db.session.flush()

        # Copiar ingredientes como registros independentes (§5.5)
        for ing in original.ingredients:
            cloned_ing = Ingredient(
                recipe_id=cloned_recipe.id,
                group_name=ing.group_name,
                quantity=ing.quantity,
                unit=ing.unit,
                name=ing.name,
                normalized_name=ing.normalized_name,
                notes=ing.notes,
                sort_order=ing.sort_order,
            )
            db.session.add(cloned_ing)

        # Copiar passos como registros independentes (§5.5)
        for stp in original.steps:
            cloned_step = Step(
                recipe_id=cloned_recipe.id,
                title=stp.title,
                instructions=stp.instructions,
                duration_minutes=stp.duration_minutes,
                temperature=stp.temperature,
                temperature_unit=stp.temperature_unit,
                notes=stp.notes,
                sort_order=stp.sort_order,
            )
            db.session.add(cloned_step)

        # Copiar dicas como registros independentes (§5.5)
        for tp in original.tips:
            cloned_tip = Tip(
                recipe_id=cloned_recipe.id,
                type=tp.type,
                content=tp.content,
                sort_order=tp.sort_order,
            )
            db.session.add(cloned_tip)

        # Copiar associação de tags
        cloned_recipe.tags = list(original.tags)

        # Copiar imagens fisicamente (§5.5)
        from app.services.image_service import ImageService
        ImageService.duplicate_recipe_images(original.id, cloned_recipe.id)

        db.session.commit()
        return cloned_recipe

    @staticmethod
    def soft_delete(recipe_id: str, unlink_subrecipes: bool = True) -> bool:
        recipe = RecipeService.get_by_id(recipe_id)
        if not recipe:
            raise ValueError("Receita não encontrada.")

        # Regra §5.7: "Não excluir automaticamente as subreceitas. Permitir excluir
        # somente a receita selecionada, mantendo as subreceitas como receitas independentes."
        if unlink_subrecipes:
            subrecipes = Recipe.query.filter(Recipe.parent_recipe_id == recipe.id).all()
            for sub in subrecipes:
                sub.parent_recipe_id = None

        recipe.deleted_at = datetime.now(timezone.utc)
        db.session.commit()
        return True

    @staticmethod
    def restore(recipe_id: str) -> bool:
        recipe = RecipeService.get_by_id(recipe_id, include_deleted=True)
        if not recipe:
            raise ValueError("Receita não encontrada.")
        recipe.deleted_at = None
        recipe.updated_at = datetime.now(timezone.utc)
        db.session.commit()
        return True

    @staticmethod
    def permanent_delete(recipe_id: str) -> bool:
        """
        Exclui permanentemente uma receita da lixeira (§13.3).
        - Desvincula subreceitas para que não fiquem corrompidas.
        - Exclui com segurança as imagens físicas vinculadas.
        - Remove do SQLite todos os relacionamentos.
        """
        recipe = RecipeService.get_by_id(recipe_id, include_deleted=True)
        if not recipe:
            raise ValueError("Receita não encontrada.")

        # Desvincular subreceitas filhas mantendo-as autônomas
        subrecipes = Recipe.query.filter(Recipe.parent_recipe_id == recipe.id).all()
        for sub in subrecipes:
            sub.parent_recipe_id = None

        # Excluir arquivos físicos de imagens antes de apagar registros
        from app.services.image_service import ImageService
        for img in list(recipe.images):
            ImageService.delete_recipe_image(img.id)

        for step in recipe.steps:
            for simg in list(step.images):
                ImageService.delete_step_image(simg.id)

        # Deletar receita (cascade all, delete-orphan limpa ingredientes, passos, dicas e notas)
        db.session.delete(recipe)
        db.session.commit()
        return True

    @staticmethod
    def empty_trash() -> int:
        """Exclui permanentemente todas as receitas na lixeira (§13.3)."""
        trashed = Recipe.query.filter(Recipe.deleted_at.is_not(None)).all()
        count = 0
        for r in trashed:
            RecipeService.permanent_delete(r.id)
            count += 1
        return count
