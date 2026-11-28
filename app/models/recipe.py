import uuid
from datetime import datetime, timezone
from app.extensions import db

class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    parent_recipe_id = db.Column(db.String(36), db.ForeignKey("recipes.id", ondelete="SET NULL"), nullable=True)
    title = db.Column(db.String(255), nullable=False, index=True)
    description = db.Column(db.Text, nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    yield_quantity = db.Column(db.Float, nullable=True)
    yield_unit = db.Column(db.String(50), nullable=True)
    prep_minutes = db.Column(db.Integer, nullable=True)
    cook_minutes = db.Column(db.Integer, nullable=True)
    rest_minutes = db.Column(db.Integer, nullable=True)
    difficulty = db.Column(db.String(20), nullable=True)  # facil, medio, dificil
    status = db.Column(db.String(30), nullable=False, default="nao_testada")  # nao_testada, testada, aprovada, em_ajuste
    favorite = db.Column(db.Boolean, nullable=False, default=False)
    source_type = db.Column(db.String(50), nullable=True)
    source_url = db.Column(db.String(500), nullable=True)
    source_author = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    deleted_at = db.Column(db.DateTime, nullable=True, index=True)

    # Relacionamentos
    category = db.relationship("Category", back_populates="recipes")
    ingredients = db.relationship(
        "Ingredient",
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="Ingredient.sort_order"
    )
    steps = db.relationship(
        "Step",
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="Step.sort_order"
    )
    tips = db.relationship(
        "Tip",
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="Tip.sort_order"
    )
    images = db.relationship(
        "RecipeImage",
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="RecipeImage.sort_order"
    )
    tags = db.relationship(
        "Tag",
        secondary="recipe_tags",
        back_populates="recipes"
    )
    cooking_notes = db.relationship(
        "CookingNote",
        back_populates="recipe",
        cascade="all, delete-orphan",
        order_by="desc(CookingNote.created_at)"
    )
    subrecipes = db.relationship(
        "Recipe",
        backref=db.backref("parent_recipe", remote_side=[id]),
        foreign_keys=[parent_recipe_id]
    )

    @property
    def total_minutes(self):
        total = 0
        if self.prep_minutes:
            total += self.prep_minutes
        if self.cook_minutes:
            total += self.cook_minutes
        if self.rest_minutes:
            total += self.rest_minutes
        return total if total > 0 else None

    @property
    def cover_image(self):
        for img in self.images:
            if img.is_cover:
                return img
        return self.images[0] if self.images else None

    @property
    def is_deleted(self):
        return self.deleted_at is not None

    @property
    def active_subrecipes(self):
        """Retorna apenas subreceitas ativas (que não estão na lixeira)."""
        return [sub for sub in self.subrecipes if sub.deleted_at is None]

    @property
    def hierarchy_chain(self):
        """Retorna lista de ancestrais da raiz até o pai direto para breadcrumbs (§5.8)."""
        chain = []
        curr = self.parent_recipe
        while curr:
            chain.append(curr)
            curr = curr.parent_recipe
        return list(reversed(chain))

    def __repr__(self):
        return f"<Recipe {self.id}: {self.title}>"
