from datetime import datetime
from app.extensions import db

class CookingNote(db.Model):
    __tablename__ = "cooking_notes"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    recipe_id = db.Column(db.String(36), db.ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=True)
    content = db.Column(db.Text, nullable=False)
    test_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Relacionamento
    recipe = db.relationship("Recipe", back_populates="cooking_notes")

    def __repr__(self):
        return f"<CookingNote {self.id}: {self.title} (Recipe: {self.recipe_id})>"
