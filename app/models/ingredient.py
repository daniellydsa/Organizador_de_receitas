from app.extensions import db

class Ingredient(db.Model):
    __tablename__ = "ingredients"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    recipe_id = db.Column(db.String(36), db.ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False, index=True)
    group_name = db.Column(db.String(100), nullable=True)
    quantity = db.Column(db.Float, nullable=True)
    unit = db.Column(db.String(50), nullable=True)
    name = db.Column(db.String(255), nullable=False, index=True)
    normalized_name = db.Column(db.String(255), nullable=True, index=True)
    notes = db.Column(db.String(255), nullable=True)  # Decisão tomada: campo único para complemento e observação
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    # Relacionamento
    recipe = db.relationship("Recipe", back_populates="ingredients")

    def __repr__(self):
        return f"<Ingredient {self.id}: {self.name} ({self.recipe_id})>"
