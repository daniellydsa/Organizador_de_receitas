import json
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app.models.recipe import Recipe
from app.services.import_service import ImportService
from app.services.recipe_service import RecipeService
from app.services.category_service import CategoryService
from app.services.tag_service import TagService

imports_bp = Blueprint("imports", __name__)

@imports_bp.route("/")
def index():
    """Tela inicial de importação (§11.2)."""
    return render_template("imports/upload.html")

@imports_bp.route("/parse", methods=["POST"])
def parse_content():
    """Recebe o arquivo (JSON/MD) ou texto colado e processa para a tela de revisão (§11.4)."""
    source_type = request.form.get("source_type", "file")
    parsed_data = None

    try:
        if source_type == "text":
            raw_text = request.form.get("pasted_text", "")
            if not raw_text.strip():
                flash("Por favor, cole o texto da receita.", "danger")
                return redirect(url_for("imports.index"))
            parsed_data = ImportService.parse_plain_text(raw_text)
        else:
            if "import_file" not in request.files:
                flash("Nenhum arquivo enviado.", "danger")
                return redirect(url_for("imports.index"))

            file = request.files["import_file"]
            if not file or file.filename == "":
                flash("Nenhum arquivo selecionado.", "danger")
                return redirect(url_for("imports.index"))

            content = file.read().decode("utf-8")
            fname = file.filename.lower()

            if fname.endswith(".json"):
                parsed_data = ImportService.parse_json(content)
            elif fname.endswith(".md") or fname.endswith(".markdown"):
                parsed_data = ImportService.parse_markdown(content)
            else:
                flash("Formato de arquivo não suportado. Por favor, envie um arquivo .json ou .md.", "danger")
                return redirect(url_for("imports.index"))

        # Verificar possíveis duplicatas (§11.7)
        duplicates = ImportService.check_duplicates(parsed_data.get("title", ""))
        categories = CategoryService.get_hierarchical_choices()
        available_tags = TagService.list_all()
        candidate_parents = (
            Recipe.query.filter(Recipe.deleted_at.is_(None))
            .order_by(Recipe.title.asc())
            .all()
        )

        return render_template(
            "imports/review.html",
            data=parsed_data,
            duplicates=duplicates,
            categories=categories,
            available_tags=available_tags,
            candidate_parents=candidate_parents
        )

    except Exception as e:
        flash(f"Erro ao interpretar receita: {str(e)}", "danger")
        return redirect(url_for("imports.index"))

@imports_bp.route("/confirm", methods=["POST"])
def confirm_import():
    """Confirmação explícita da importação pelo usuário e persistência no SQLite (§11.4)."""
    try:
        # Extrair dados do formulário de revisão
        raw_payload = request.form.get("recipe_data")
        if raw_payload:
            data = json.loads(raw_payload)
        else:
            data = {
                "title": request.form.get("title"),
                "description": request.form.get("description"),
                "category_id": request.form.get("category_id") or None,
                "parent_recipe_id": request.form.get("parent_recipe_id") or None,
                "yield_quantity": request.form.get("yield_quantity") or None,
                "yield_unit": request.form.get("yield_unit") or None,
                "prep_minutes": request.form.get("prep_minutes") or None,
                "cook_minutes": request.form.get("cook_minutes") or None,
                "status": request.form.get("status", "nao_testada"),
                "tags": request.form.getlist("tags") or [],
                "ingredients": [],
                "steps": [],
                "tips": []
            }

        # Tratar categoria se foi informada pelo nome no JSON/MD e não associada a ID
        category_id = data.get("category_id")
        if not category_id and data.get("category_name"):
            cat_name = data["category_name"].strip()
            # Procurar existente ou criar
            cat = CategoryService.list_all()
            matched = next((c for c in cat if c.name.lower() == cat_name.lower()), None)
            if matched:
                data["category_id"] = matched.id
            else:
                new_cat = CategoryService.create_category(name=cat_name)
                data["category_id"] = new_cat.id

        recipe = RecipeService.create_recipe(data)
        flash(f'Receita "{recipe.title}" importada e salva com sucesso!', "success")
        return redirect(url_for("recipes.detail", id=recipe.id))

    except Exception as e:
        flash(f"Erro ao salvar receita importada: {str(e)}", "danger")
        return redirect(url_for("imports.index"))
