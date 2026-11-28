from datetime import datetime
from app.extensions import db

class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    parent_id = db.Column(db.Integer, db.ForeignKey("categories.id", ondelete="SET NULL"), nullable=True, index=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Relacionamento auto-referencial para subcategorias
    subcategories = db.relationship(
        "Category",
        backref=db.backref("parent", remote_side=[id]),
        order_by="Category.sort_order"
    )
    recipes = db.relationship("Recipe", back_populates="category")

    def get_ancestor_ids(self):
        """Retorna a lista de IDs de todos os ancestrais para validação de ciclos."""
        ancestors = []
        curr = self.parent
        while curr:
            ancestors.append(curr.id)
            curr = curr.parent
        return ancestors

    def __repr__(self):
        return f"<Category {self.id}: {self.name}>"
