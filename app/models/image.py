from datetime import datetime
from app.extensions import db

class RecipeImage(db.Model):
    __tablename__ = "recipe_images"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    recipe_id = db.Column(db.String(36), db.ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False, index=True)
    file_path = db.Column(db.String(500), nullable=False)
    thumbnail_path = db.Column(db.String(500), nullable=True)
    caption = db.Column(db.String(255), nullable=True)
    is_cover = db.Column(db.Boolean, nullable=False, default=False)
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Relacionamento
    recipe = db.relationship("Recipe", back_populates="images")

    def __repr__(self):
        return f"<RecipeImage {self.id}: {self.file_path} (Recipe: {self.recipe_id})>"


class StepImage(db.Model):
    __tablename__ = "step_images"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    step_id = db.Column(db.Integer, db.ForeignKey("steps.id", ondelete="CASCADE"), nullable=False, index=True)
    file_path = db.Column(db.String(500), nullable=False)
    caption = db.Column(db.String(255), nullable=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    # Relacionamento
    step = db.relationship("Step", back_populates="images")

    def __repr__(self):
        return f"<StepImage {self.id}: {self.file_path} (Step: {self.step_id})>"
