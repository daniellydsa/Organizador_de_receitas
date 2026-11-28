from app.extensions import db
from app.models.category import Category
from app.models.recipe import Recipe
from app.services.recipe_service import normalize_text

class CategoryService:
    @staticmethod
    def get_by_id(category_id: int) -> Category:
        return db.session.get(Category, category_id)

    @staticmethod
    def list_roots():
        """Retorna categorias raiz (sem pai), ordenadas por sort_order e nome."""
        return Category.query.filter(Category.parent_id.is_(None)).order_by(Category.sort_order, Category.name).all()

    @staticmethod
    def list_all():
        """Retorna todas as categorias."""
        return Category.query.order_by(Category.sort_order, Category.name).all()

    @staticmethod
    def get_recipe_count(category_id: int) -> int:
        """Retorna quantidade de receitas ativas vinculadas a esta categoria."""
        return Recipe.query.filter(
            Recipe.category_id == category_id,
            Recipe.deleted_at.is_(None)
        ).count()

    @staticmethod
    def get_descendant_ids(category_id: int) -> set:
        """Obtém todos os IDs de categorias filhas/descendentes recursivamente."""
        descendants = set()
        to_check = [category_id]
        while to_check:
            curr_id = to_check.pop()
            children = Category.query.filter(Category.parent_id == curr_id).all()
            for child in children:
                if child.id not in descendants:
                    descendants.add(child.id)
                    to_check.append(child.id)
        return descendants

    @staticmethod
    def create_category(name: str, description: str = None, parent_id: int = None, sort_order: int = 0) -> Category:
        name = (name or "").strip()
        if not name:
            raise ValueError("O nome da categoria é obrigatório.")

        # Validar categoria pai existente
        if parent_id:
            parent = CategoryService.get_by_id(parent_id)
            if not parent:
                raise ValueError("Categoria pai indicada não existe.")

        # Validar nome único no mesmo nível (§6.4)
        norm_name = normalize_text(name)
        existing = Category.query.filter(Category.parent_id == parent_id).all()
        for cat in existing:
            if normalize_text(cat.name) == norm_name:
                raise ValueError(f"Já existe uma categoria chamada '{cat.name}' neste mesmo nível.")

        category = Category(
            name=name,
            description=(description or "").strip() or None,
            parent_id=parent_id,
            sort_order=sort_order or 0
        )
        db.session.add(category)
        db.session.commit()
        return category

    @staticmethod
    def update_category(category_id: int, name: str, description: str = None, parent_id: int = None, sort_order: int = 0) -> Category:
        category = CategoryService.get_by_id(category_id)
        if not category:
            raise ValueError("Categoria não encontrada.")

        name = (name or "").strip()
        if not name:
            raise ValueError("O nome da categoria é obrigatório.")

        # Impedir ciclos de hierarquia (§6.4)
        if parent_id:
            if parent_id == category_id:
                raise ValueError("Uma categoria não pode ser subcategoria de si mesma.")
            descendants = CategoryService.get_descendant_ids(category_id)
            if parent_id in descendants:
                raise ValueError("Relacionamento circular detectado: a categoria pai não pode ser uma de suas próprias subcategorias.")

        # Validar nome único no mesmo nível (excluindo ela própria)
        norm_name = normalize_text(name)
        existing = Category.query.filter(
            Category.parent_id == parent_id,
            Category.id != category_id
        ).all()
        for cat in existing:
            if normalize_text(cat.name) == norm_name:
                raise ValueError(f"Já existe outra categoria chamada '{cat.name}' neste mesmo nível.")

        category.name = name
        category.description = (description or "").strip() or None
        category.parent_id = parent_id
        category.sort_order = sort_order or 0

        db.session.commit()
        return category

    @staticmethod
    def delete_category(category_id: int, reassign_to_id: int = None) -> bool:
        category = CategoryService.get_by_id(category_id)
        if not category:
            raise ValueError("Categoria não encontrada.")

        # Regra §6.4: "Nunca excluir receitas automaticamente ao excluir categoria."
        recipes = Recipe.query.filter(Recipe.category_id == category_id).all()
        if recipes:
            new_target_id = None
            if reassign_to_id and reassign_to_id != category_id:
                target = CategoryService.get_by_id(reassign_to_id)
                if target:
                    new_target_id = target.id

            for recipe in recipes:
                recipe.category_id = new_target_id

        # Realocar subcategorias para o pai da categoria excluída
        subcategories = Category.query.filter(Category.parent_id == category_id).all()
        for sub in subcategories:
            sub.parent_id = category.parent_id

        db.session.delete(category)
        db.session.commit()
        return True

    @staticmethod
    def get_hierarchical_choices() -> list:
        """
        Retorna lista de tuplas (id, 'Nome com recuo visual') para selects em formulários.
        Ex: [(1, 'Doces'), (2, '— Bolos'), (3, '—— Bolos Caseiros')]
        """
        choices = []

        def _traverse(parent_id, depth=0):
            prefix = "— " * depth if depth > 0 else ""
            query = Category.query.filter(Category.parent_id == parent_id).order_by(Category.sort_order, Category.name).all()
            for cat in query:
                choices.append((cat.id, f"{prefix}{cat.name}"))
                _traverse(cat.id, depth + 1)

        _traverse(None, 0)
        return choices
