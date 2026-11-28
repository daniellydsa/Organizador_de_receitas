from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app.services.category_service import CategoryService

categories_bp = Blueprint("categories", __name__)

@categories_bp.route("/")
def list_categories():
    roots = CategoryService.list_roots()
    all_categories = CategoryService.list_all()
    hierarchical_choices = CategoryService.get_hierarchical_choices()

    # Mapear contagens de receitas por categoria
    category_counts = {cat.id: CategoryService.get_recipe_count(cat.id) for cat in all_categories}

    return render_template(
        "categories/list.html",
        roots=roots,
        all_categories=all_categories,
        hierarchical_choices=hierarchical_choices,
        category_counts=category_counts,
    )

@categories_bp.route("/", methods=["POST"])
def create_category():
    name = request.form.get("name")
    description = request.form.get("description")
    parent_id = request.form.get("parent_id", type=int)
    sort_order = request.form.get("sort_order", 0, type=int)

    try:
        CategoryService.create_category(
            name=name,
            description=description,
            parent_id=parent_id or None,
            sort_order=sort_order
        )
        flash("Categoria criada com sucesso!", "success")
    except ValueError as e:
        flash(str(e), "danger")
    except Exception as e:
        flash(f"Erro ao criar categoria: {str(e)}", "danger")

    return redirect(url_for("categories.list_categories"))

@categories_bp.route("/<int:id>/edit", methods=["POST"])
def edit_category(id):
    name = request.form.get("name")
    description = request.form.get("description")
    parent_id = request.form.get("parent_id", type=int)
    sort_order = request.form.get("sort_order", 0, type=int)

    try:
        CategoryService.update_category(
            category_id=id,
            name=name,
            description=description,
            parent_id=parent_id or None,
            sort_order=sort_order
        )
        flash("Categoria atualizada com sucesso!", "success")
    except ValueError as e:
        flash(str(e), "danger")
    except Exception as e:
        flash(f"Erro ao atualizar categoria: {str(e)}", "danger")

    return redirect(url_for("categories.list_categories"))

@categories_bp.route("/<int:id>/delete", methods=["POST"])
def delete_category(id):
    reassign_to = request.form.get("reassign_to", type=int)

    try:
        CategoryService.delete_category(category_id=id, reassign_to_id=reassign_to)
        flash("Categoria excluída com sucesso. Receitas e subcategorias foram devidamente preservadas.", "info")
    except ValueError as e:
        flash(str(e), "danger")
    except Exception as e:
        flash(f"Erro ao excluir categoria: {str(e)}", "danger")

    return redirect(url_for("categories.list_categories"))
