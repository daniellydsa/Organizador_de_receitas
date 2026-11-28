import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, abort
from app.services.recipe_service import RecipeService
from app.services.category_service import CategoryService
from app.services.tag_service import TagService
from app.services.image_service import ImageService
from app.services.search_service import SearchService
from app.models.category import Category
from app.models.tag import Tag
from app.models.recipe import Recipe

recipes_bp = Blueprint("recipes", __name__)

def _extract_recipe_payload():
    """Extrai os dados da requisição, suportando tanto payload JSON quanto form POST."""
    if request.is_json:
        return request.get_json()
    
    # Se o form enviou um campo JSON em 'recipe_data'
    if "recipe_data" in request.form:
        try:
            return json.loads(request.form["recipe_data"])
        except Exception:
            pass

    # Extração clássica de formulário caso enviado sem o serializador JS
    data = {
        "title": request.form.get("title"),
        "description": request.form.get("description"),
        "category_id": request.form.get("category_id"),
        "parent_recipe_id": request.form.get("parent_recipe_id") or None,
        "yield_quantity": request.form.get("yield_quantity"),
        "yield_unit": request.form.get("yield_unit"),
        "prep_minutes": request.form.get("prep_minutes"),
        "cook_minutes": request.form.get("cook_minutes"),
        "rest_minutes": request.form.get("rest_minutes"),
        "difficulty": request.form.get("difficulty"),
        "status": request.form.get("status", "nao_testada"),
        "favorite": bool(request.form.get("favorite")),
        "source_type": request.form.get("source_type"),
        "source_url": request.form.get("source_url"),
        "source_author": request.form.get("source_author"),
        "tags": request.form.getlist("tags") or [],
        "ingredients": [],
        "steps": [],
        "tips": [],
    }
    return data

@recipes_bp.route("/")
def list_recipes():
    category_id = request.args.get("category_id", type=int)
    tag_ids = request.args.getlist("tag_ids")
    tag_mode = request.args.get("tag_mode", "any")
    status = request.args.get("status")
    favorite = request.args.get("favorite")
    difficulty = request.args.get("difficulty")
    recipe_type = request.args.get("recipe_type", "all")
    max_prep = request.args.get("max_prep_minutes", type=int)

    # Ingredientes
    ingredients_raw = request.args.get("ingredients", "")
    ingredient_names = [i.strip() for i in ingredients_raw.split(",") if i.strip()]
    ingredient_mode = request.args.get("ingredient_mode", "all")

    search_q = request.args.get("q")
    sort_by = request.args.get("sort", "recent")
    view_mode = request.args.get("view", "grid")  # 'grid' ou 'list' (§9.1)
    page = request.args.get("page", 1, type=int)

    pagination = SearchService.search_recipes(
        q=search_q,
        category_id=category_id,
        tag_ids=tag_ids,
        tag_mode=tag_mode,
        status=status,
        favorite=favorite,
        difficulty=difficulty,
        max_prep_minutes=max_prep,
        recipe_type=recipe_type,
        ingredient_names=ingredient_names,
        ingredient_mode=ingredient_mode,
        sort_by=sort_by,
        page=page,
        per_page=20
    )

    categories = CategoryService.get_hierarchical_choices()
    available_tags = TagService.list_all()

    return render_template(
        "recipes/list.html",
        pagination=pagination,
        recipes=pagination.items,
        categories=categories,
        available_tags=available_tags,
        current_category=category_id,
        current_tag_ids=[int(t) for t in tag_ids if str(t).isdigit()],
        current_tag_mode=tag_mode,
        current_status=status,
        current_favorite=favorite,
        current_difficulty=difficulty,
        current_recipe_type=recipe_type,
        current_ingredients=ingredients_raw,
        current_ingredient_mode=ingredient_mode,
        current_sort=sort_by,
        current_view=view_mode,
        search_query=search_q,
    )

@recipes_bp.route("/new", methods=["GET", "POST"])
def create_recipe():
    if request.method == "POST":
        data = _extract_recipe_payload()
        try:
            recipe = RecipeService.create_recipe(data)
            flash("Receita cadastrada com sucesso!", "success")
            if request.is_json:
                return jsonify({"status": "success", "id": recipe.id, "redirect": url_for("recipes.detail", id=recipe.id)})
            return redirect(url_for("recipes.detail", id=recipe.id))
        except ValueError as e:
            flash(str(e), "danger")
            if request.is_json:
                return jsonify({"status": "error", "message": str(e)}), 400
        except Exception as e:
            flash(f"Erro ao salvar receita: {str(e)}", "danger")
            if request.is_json:
                return jsonify({"status": "error", "message": str(e)}), 500

    categories = CategoryService.get_hierarchical_choices()
    available_tags = TagService.list_all()

    parent_id = request.args.get("parent_id")
    parent_recipe = RecipeService.get_by_id(parent_id) if parent_id else None

    # Candidatos a receita principal (§5.2)
    candidate_parents = Recipe.query.filter(Recipe.deleted_at.is_(None)).order_by(Recipe.title.asc()).all()

    return render_template(
        "recipes/form.html",
        recipe=None,
        categories=categories,
        available_tags=available_tags,
        parent_recipe=parent_recipe,
        candidate_parents=candidate_parents,
    )

@recipes_bp.route("/<id>")
def detail(id):
    recipe = RecipeService.get_by_id(id)
    if not recipe:
        abort(404)

    # Organizar ingredientes por grupo para exibição agradável
    grouped_ingredients = {}
    ungrouped_ingredients = []
    for ing in recipe.ingredients:
        if ing.group_name:
            if ing.group_name not in grouped_ingredients:
                grouped_ingredients[ing.group_name] = []
            grouped_ingredients[ing.group_name].append(ing)
        else:
            ungrouped_ingredients.append(ing)

    return render_template(
        "recipes/detail.html",
        recipe=recipe,
        grouped_ingredients=grouped_ingredients,
        ungrouped_ingredients=ungrouped_ingredients,
    )

@recipes_bp.route("/<id>/edit", methods=["GET", "POST"])
def edit_recipe(id):
    recipe = RecipeService.get_by_id(id)
    if not recipe:
        abort(404)

    if request.method == "POST":
        data = _extract_recipe_payload()
        try:
            RecipeService.update_recipe(recipe, data)
            flash("Receita atualizada com sucesso!", "success")
            if request.is_json:
                return jsonify({"status": "success", "id": recipe.id, "redirect": url_for("recipes.detail", id=recipe.id)})
            return redirect(url_for("recipes.detail", id=recipe.id))
        except ValueError as e:
            flash(str(e), "danger")
            if request.is_json:
                return jsonify({"status": "error", "message": str(e)}), 400
        except Exception as e:
            flash(f"Erro ao atualizar receita: {str(e)}", "danger")
            if request.is_json:
                return jsonify({"status": "error", "message": str(e)}), 500

    categories = CategoryService.get_hierarchical_choices()
    available_tags = TagService.list_all()

    # Candidatos a pai (excluindo ela mesma e seus descendentes para impedir ciclos §5.2)
    descendant_ids = RecipeService.get_descendant_ids(recipe.id)
    excluded_ids = descendant_ids.union({recipe.id})
    candidate_parents = (
        Recipe.query.filter(
            Recipe.deleted_at.is_(None),
            ~Recipe.id.in_(excluded_ids)
        ).order_by(Recipe.title.asc()).all()
    )

    return render_template(
        "recipes/form.html",
        recipe=recipe,
        categories=categories,
        available_tags=available_tags,
        parent_recipe=recipe.parent_recipe,
        candidate_parents=candidate_parents,
    )

@recipes_bp.route("/<id>/delete", methods=["POST"])
def delete_recipe(id):
    unlink_sub = request.form.get("unlink_subrecipes", "1") == "1"
    try:
        RecipeService.soft_delete(id, unlink_subrecipes=unlink_sub)
        flash("Receita movida para a lixeira.", "info")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("recipes.list_recipes"))

@recipes_bp.route("/<id>/duplicate", methods=["POST"])
def duplicate_recipe(id):
    new_title = request.form.get("title")
    make_subrecipe_of = request.form.get("make_subrecipe_of") or None
    try:
        cloned = RecipeService.duplicate_recipe(
            recipe_id=id,
            new_title=new_title,
            make_subrecipe_of=make_subrecipe_of
        )
        flash(f'Receita duplicada com sucesso como "{cloned.title}"!', "success")
        return redirect(url_for("recipes.detail", id=cloned.id))
    except ValueError as e:
        flash(str(e), "danger")
        return redirect(url_for("recipes.detail", id=id))

@recipes_bp.route("/<id>/unlink", methods=["POST"])
def unlink_recipe(id):
    try:
        RecipeService.unlink_subrecipe(id)
        flash("Receita desvinculada com sucesso. Agora é uma receita independente.", "success")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("recipes.detail", id=id))

# --- Rotas de Imagens (§4.6) ---

@recipes_bp.route("/<id>/images/upload", methods=["POST"])
def upload_recipe_image(id):
    if "image" not in request.files:
        flash("Nenhum arquivo de imagem foi enviado.", "danger")
        return redirect(url_for("recipes.detail", id=id))

    file = request.files["image"]
    if file.filename == "":
        flash("Nenhum arquivo selecionado.", "danger")
        return redirect(url_for("recipes.detail", id=id))

    caption = request.form.get("caption")
    is_cover = bool(request.form.get("is_cover"))

    try:
        ImageService.save_recipe_image(id, file, caption=caption, is_cover=is_cover)
        flash("Imagem enviada e processada com sucesso!", "success")
    except ValueError as e:
        flash(str(e), "danger")
    except Exception as e:
        flash(f"Erro ao processar imagem: {str(e)}", "danger")

    return redirect(url_for("recipes.detail", id=id))

@recipes_bp.route("/<id>/images/<int:image_id>/cover", methods=["POST"])
def set_cover_image(id, image_id):
    try:
        ImageService.set_cover(id, image_id)
        flash("Imagem de capa atualizada com sucesso!", "success")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("recipes.detail", id=id))

@recipes_bp.route("/<id>/images/<int:image_id>/delete", methods=["POST"])
def delete_recipe_image(id, image_id):
    try:
        ImageService.delete_recipe_image(image_id)
        flash("Imagem excluída com sucesso.", "info")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("recipes.detail", id=id))

@recipes_bp.route("/steps/<int:step_id>/images/upload", methods=["POST"])
def upload_step_image(step_id):
    if "image" not in request.files:
        flash("Nenhum arquivo de imagem enviado.", "danger")
        return redirect(request.referrer or url_for("recipes.list_recipes"))

    file = request.files["image"]
    caption = request.form.get("caption")

    try:
        ImageService.save_step_image(step_id, file, caption=caption)
        flash("Imagem adicionada ao passo com sucesso!", "success")
    except ValueError as e:
        flash(str(e), "danger")
    except Exception as e:
        flash(f"Erro ao processar imagem do passo: {str(e)}", "danger")

    return redirect(request.referrer or url_for("recipes.list_recipes"))

@recipes_bp.route("/steps/images/<int:step_image_id>/delete", methods=["POST"])
def delete_step_image(step_image_id):
    try:
        ImageService.delete_step_image(step_image_id)
        flash("Imagem do passo removida.", "info")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(request.referrer or url_for("recipes.list_recipes"))

@recipes_bp.route("/<id>/restore", methods=["POST"])
def restore_recipe(id):
    try:
        RecipeService.restore(id)
        flash("Receita restaurada com sucesso!", "success")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("recipes.detail", id=id))

@recipes_bp.route("/<id>/permanent-delete", methods=["POST"])
def permanent_delete_recipe(id):
    try:
        RecipeService.permanent_delete(id)
        flash("Receita excluída definitivamente.", "info")
    except ValueError as e:
        flash(str(e), "danger")
    return redirect(url_for("recipes.trash"))

@recipes_bp.route("/trash/empty", methods=["POST"])
def empty_trash():
    try:
        count = RecipeService.empty_trash()
        flash(f"{count} receita(s) foram excluídas definitivamente da lixeira.", "info")
    except Exception as e:
        flash(f"Erro ao esvaziar lixeira: {str(e)}", "danger")
    return redirect(url_for("recipes.trash"))

@recipes_bp.route("/<id>/favorite", methods=["POST"])
def toggle_favorite(id):
    try:
        is_fav = RecipeService.toggle_favorite(id)
        if request.is_json or request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify({"status": "success", "favorite": is_fav})
        flash("Status de favorita atualizado!", "success")
    except ValueError as e:
        if request.is_json or request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return jsonify({"status": "error", "message": str(e)}), 404
        flash(str(e), "danger")
    return redirect(request.referrer or url_for("recipes.detail", id=id))

@recipes_bp.route("/trash")
def trash():
    # Visualização de lixeira lógica (§13.2)
    deleted_recipes = (
        Recipe.query.filter(Recipe.deleted_at.is_not(None))
        .order_by(Recipe.deleted_at.desc())
        .all()
    )
    return render_template("recipes/trash.html", recipes=deleted_recipes)
