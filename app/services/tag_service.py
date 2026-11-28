from app.extensions import db
from app.models.tag import Tag
from app.models.recipe import Recipe
from app.services.recipe_service import normalize_text

class TagService:
    @staticmethod
    def get_by_id(tag_id: int) -> Tag:
        return db.session.get(Tag, tag_id)

    @staticmethod
    def get_by_name(name: str) -> Tag:
        norm = normalize_text(name)
        return Tag.query.filter(Tag.normalized_name == norm).first()

    @staticmethod
    def list_all():
        """Retorna todas as tags ordenadas alfabeticamente."""
        return Tag.query.order_by(Tag.name.asc()).all()

    @staticmethod
    def list_all_with_counts():
        """Retorna lista de dicionários com dados da tag e contagem de receitas ativas."""
        tags = Tag.query.order_by(Tag.name.asc()).all()
        result = []
        for tag in tags:
            active_count = sum(1 for r in tag.recipes if r.deleted_at is None)
            result.append({
                "tag": tag,
                "recipe_count": active_count
            })
        return result

    @staticmethod
    def create_tag(name: str, color: str = "#28a745") -> Tag:
        name = (name or "").strip()
        if not name:
            raise ValueError("O nome da tag é obrigatório.")

        norm = normalize_text(name)
        existing = Tag.query.filter(Tag.normalized_name == norm).first()
        if existing:
            raise ValueError(f"A tag '{existing.name}' já existe.")

        tag = Tag(
            name=name,
            normalized_name=norm,
            color=color or "#28a745"
        )
        db.session.add(tag)
        db.session.commit()
        return tag

    @staticmethod
    def get_or_create(name: str, color: str = "#28a745") -> Tag:
        name = (name or "").strip()
        if not name:
            return None
        norm = normalize_text(name)
        tag = Tag.query.filter(Tag.normalized_name == norm).first()
        if not tag:
            tag = Tag(name=name, normalized_name=norm, color=color or "#28a745")
            db.session.add(tag)
            db.session.commit()
        return tag

    @staticmethod
    def update_tag(tag_id: int, name: str, color: str = None) -> Tag:
        tag = TagService.get_by_id(tag_id)
        if not tag:
            raise ValueError("Tag não encontrada.")

        name = (name or "").strip()
        if not name:
            raise ValueError("O nome da tag é obrigatório.")

        norm = normalize_text(name)
        existing = Tag.query.filter(Tag.normalized_name == norm, Tag.id != tag_id).first()
        if existing:
            raise ValueError(f"Já existe outra tag com o nome '{existing.name}'.")

        tag.name = name
        tag.normalized_name = norm
        if color:
            tag.color = color

        db.session.commit()
        return tag

    @staticmethod
    def delete_tag(tag_id: int) -> bool:
        tag = TagService.get_by_id(tag_id)
        if not tag:
            raise ValueError("Tag não encontrada.")

        # Regra §7.4: "Excluir tag não deverá excluir receitas."
        # A associação com receitas é desfeita automaticamente via relacionamento many-to-many
        db.session.delete(tag)
        db.session.commit()
        return True

    @staticmethod
    def sync_recipe_tags(recipe: Recipe, tag_identifiers: list):
        """
        Sincroniza as tags de uma receita.
        tag_identifiers pode conter IDs inteiros ou strings de nomes de tags.
        """
        resolved_tags = []
        for item in tag_identifiers:
            if isinstance(item, int) or (isinstance(item, str) and item.isdigit()):
                t = TagService.get_by_id(int(item))
                if t:
                    resolved_tags.append(t)
            elif isinstance(item, str) and item.strip():
                t = TagService.get_or_create(item.strip())
                if t and t not in resolved_tags:
                    resolved_tags.append(t)

        recipe.tags = resolved_tags
        db.session.commit()
