from sqlalchemy import or_, and_, func
from app.extensions import db
from app.models.recipe import Recipe
from app.models.ingredient import Ingredient
from app.models.step import Step
from app.models.tip import Tip
from app.models.tag import Tag
from app.models.category import Category
from app.services.recipe_service import normalize_text
from app.services.category_service import CategoryService

class SearchService:
    @staticmethod
    def search_recipes(
        q: str = None,
        category_id: int = None,
        tag_ids: list = None,
        tag_mode: str = "any",  # 'any' (OR) ou 'all' (AND) (§7.4)
        status: str = None,
        favorite: bool = None,
        difficulty: str = None,
        max_prep_minutes: int = None,
        max_total_minutes: int = None,
        recipe_type: str = "all",  # 'all', 'main', 'subrecipe' (§8.5)
        ingredient_names: list = None,
        ingredient_mode: str = "all",  # 'all' (AND) ou 'any' (OR) (§8.4)
        sort_by: str = "recent",
        page: int = 1,
        per_page: int = 20
    ):
        # Apenas receitas ativas (fora da lixeira §13)
        query = Recipe.query.filter(Recipe.deleted_at.is_(None))

        # 1. Pesquisa Global Multi-campo (§8.1, §8.2, §8.3)
        if q and q.strip():
            raw_tokens = q.strip().split()
            token_filters = []

            for token in raw_tokens:
                raw_like = f"%{token}%"
                norm_like = f"%{normalize_text(token)}%"

                token_clause = or_(
                    # Título e Descrição
                    Recipe.title.ilike(raw_like),
                    Recipe.description.ilike(raw_like),
                    # Ingredientes (nome normalizado e notas/complemento)
                    Recipe.ingredients.any(
                        or_(
                            Ingredient.name.ilike(raw_like),
                            Ingredient.normalized_name.ilike(norm_like),
                            Ingredient.notes.ilike(raw_like)
                        )
                    ),
                    # Passos (título, instruções, notas)
                    Recipe.steps.any(
                        or_(
                            Step.title.ilike(raw_like),
                            Step.instructions.ilike(raw_like),
                            Step.notes.ilike(raw_like)
                        )
                    ),
                    # Dicas
                    Recipe.tips.any(
                        Tip.content.ilike(raw_like)
                    ),
                    # Tags
                    Recipe.tags.any(
                        or_(
                            Tag.name.ilike(raw_like),
                            Tag.normalized_name.ilike(norm_like)
                        )
                    ),
                    # Categorias
                    Recipe.category.has(
                        Category.name.ilike(raw_like)
                    )
                )
                token_filters.append(token_clause)

            # Todas as palavras da busca devem estar presentes (AND entre tokens §8.2)
            query = query.filter(and_(*token_filters))

        # 2. Filtro Específico de Ingredientes (§8.4)
        if ingredient_names:
            clean_ings = [i.strip() for i in ingredient_names if i and i.strip()]
            if clean_ings:
                if ingredient_mode == "any":
                    # Pelo menos um dos ingredientes
                    query = query.filter(
                        Recipe.ingredients.any(
                            or_(*[
                                or_(
                                    Ingredient.name.ilike(f"%{ing}%"),
                                    Ingredient.normalized_name.ilike(f"%{normalize_text(ing)}%")
                                )
                                for ing in clean_ings
                            ])
                        )
                    )
                else:
                    # Todos os ingredientes especificados (modo 'all')
                    for ing in clean_ings:
                        query = query.filter(
                            Recipe.ingredients.any(
                                or_(
                                    Ingredient.name.ilike(f"%{ing}%"),
                                    Ingredient.normalized_name.ilike(f"%{normalize_text(ing)}%")
                                )
                            )
                        )

        # 3. Filtro por Categoria (incluindo subcategorias filhas §8.5)
        if category_id:
            descendant_ids = CategoryService.get_descendant_ids(category_id)
            all_cat_ids = list(descendant_ids.union({category_id}))
            query = query.filter(Recipe.category_id.in_(all_cat_ids))

        # 4. Filtro por Tags com modos AND / OR (§7.4 e §8.5)
        if tag_ids:
            clean_tag_ids = [int(tid) for tid in tag_ids if str(tid).isdigit()]
            if clean_tag_ids:
                if tag_mode == "all":
                    # Receita deve conter todas as tags selecionadas (AND)
                    for tid in clean_tag_ids:
                        query = query.filter(Recipe.tags.any(Tag.id == tid))
                else:
                    # Receita deve conter pelo menos uma das tags (OR)
                    query = query.filter(Recipe.tags.any(Tag.id.in_(clean_tag_ids)))

        # 5. Filtro por Status
        if status:
            query = query.filter(Recipe.status == status)

        # 6. Filtro por Favoritas
        if favorite in [True, "true", "1", 1]:
            query = query.filter(Recipe.favorite.is_(True))

        # 7. Filtro por Dificuldade
        if difficulty:
            query = query.filter(Recipe.difficulty == difficulty)

        # 8. Filtro por Tempo Máximo de Preparo
        if max_prep_minutes and max_prep_minutes > 0:
            query = query.filter(Recipe.prep_minutes <= max_prep_minutes)

        # 9. Filtro por Tempo Total
        if max_total_minutes and max_total_minutes > 0:
            total_calc = (
                func.coalesce(Recipe.prep_minutes, 0) +
                func.coalesce(Recipe.cook_minutes, 0) +
                func.coalesce(Recipe.rest_minutes, 0)
            )
            query = query.filter(total_calc <= max_total_minutes)

        # 10. Filtro por Tipo de Receita (Principal ou Subreceita §8.5)
        if recipe_type == "main":
            query = query.filter(Recipe.parent_recipe_id.is_(None))
        elif recipe_type == "subrecipe":
            query = query.filter(Recipe.parent_recipe_id.is_not(None))

        # 11. Ordenação (§8.6)
        total_time_expr = func.coalesce(Recipe.prep_minutes, 0) + func.coalesce(Recipe.cook_minutes, 0)

        if sort_by == "az":
            query = query.order_by(Recipe.title.asc())
        elif sort_by == "za":
            query = query.order_by(Recipe.title.desc())
        elif sort_by == "oldest":
            query = query.order_by(Recipe.created_at.asc())
        elif sort_by == "updated":
            query = query.order_by(Recipe.updated_at.desc())
        elif sort_by == "shortest_time":
            query = query.order_by(total_time_expr.asc(), Recipe.title.asc())
        elif sort_by == "longest_time":
            query = query.order_by(total_time_expr.desc(), Recipe.title.asc())
        elif sort_by == "favorite":
            query = query.order_by(Recipe.favorite.desc(), Recipe.created_at.desc())
        else:  # 'recent' padrão
            query = query.order_by(Recipe.created_at.desc())

        return query.paginate(page=page, per_page=per_page, error_out=False)
