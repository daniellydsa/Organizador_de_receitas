from datetime import datetime
from app.extensions import db

recipe_tags = db.Table(
    "recipe_tags",
    db.Column("recipe_id", db.String(36), db.ForeignKey("recipes.id", ondelete="CASCADE"), primary_key=True),
    db.Column("tag_id", db.Integer, db.ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)
)

class Tag(db.Model):
    __tablename__ = "tags"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    normalized_name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    color = db.Column(db.String(20), nullable=True, default="#28a745")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Relacionamento
    recipes = db.relationship(
        "Recipe",
        secondary=recipe_tags,
        back_populates="tags"
    )

    def __repr__(self):
        return f"<Tag {self.id}: {self.name}>"
