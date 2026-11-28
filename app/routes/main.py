from flask import Blueprint, render_template, request, jsonify
from app.models import Recipe, Category, Tag
from app.services.search_service import SearchService

main_bp = Blueprint("main", __name__)

@main_bp.route("/")
def index():
    # Página inicial conforme §3.3
    recent_recipes = (
        Recipe.query.filter(Recipe.deleted_at.is_(None))
        .order_by(Recipe.created_at.desc())
        .limit(6)
        .all()
    )
    total_recipes = Recipe.query.filter(Recipe.deleted_at.is_(None)).count()
    categories = Category.query.order_by(Category.sort_order).all()
    
    return render_template(
        "index.html",
        recent_recipes=recent_recipes,
        total_recipes=total_recipes,
        categories=categories,
    )

@main_bp.route("/api/search")
def api_search():
    """Endpoint oficial de busca interna (§15.7)."""
    q = request.args.get("q")
    category_id = request.args.get("category_id", type=int)
    tag_ids = request.args.getlist("tag_ids")
    tag_mode = request.args.get("tag_mode", "any")
    status = request.args.get("status")
    favorite = request.args.get("favorite")
    difficulty = request.args.get("difficulty")
    max_prep_minutes = request.args.get("max_prep_minutes", type=int)
    max_total_minutes = request.args.get("max_total_minutes", type=int)
    recipe_type = request.args.get("recipe_type", "all")

    # Ingredientes
    ingredients_raw = request.args.get("ingredients", "")
    ingredient_names = [i.strip() for i in ingredients_raw.split(",") if i.strip()]
    ingredient_mode = request.args.get("ingredient_mode", "all")

    sort_by = request.args.get("sort", "recent")
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 20, type=int)

    pagination = SearchService.search_recipes(
        q=q,
        category_id=category_id,
        tag_ids=tag_ids,
        tag_mode=tag_mode,
        status=status,
        favorite=favorite,
        difficulty=difficulty,
        max_prep_minutes=max_prep_minutes,
        max_total_minutes=max_total_minutes,
        recipe_type=recipe_type,
        ingredient_names=ingredient_names,
        ingredient_mode=ingredient_mode,
        sort_by=sort_by,
        page=page,
        per_page=per_page
    )

    items = []
    for r in pagination.items:
        items.append({
            "id": r.id,
            "title": r.title,
            "description": r.description,
            "cover_image": f"/uploads/{r.cover_image.thumbnail_path or r.cover_image.file_path}" if r.cover_image else None,
            "category": r.category.name if r.category else None,
            "category_id": r.category_id,
            "tags": [{"name": t.name, "color": t.color} for t in r.tags],
            "difficulty": r.difficulty,
            "status": r.status,
            "favorite": r.favorite,
            "total_minutes": r.total_minutes,
            "yield_quantity": r.yield_quantity,
            "yield_unit": r.yield_unit,
            "has_subrecipes": len(r.active_subrecipes) > 0,
        })

    return jsonify({
        "total": pagination.total,
        "page": pagination.page,
        "pages": pagination.pages,
        "per_page": pagination.per_page,
        "items": items
    })
