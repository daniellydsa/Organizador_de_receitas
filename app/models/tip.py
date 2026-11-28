from app.extensions import db

class Tip(db.Model):
    __tablename__ = "tips"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    recipe_id = db.Column(db.String(36), db.ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False, index=True)
    type = db.Column(db.String(50), nullable=True)  # dica, substituicao, conservacao, congelamento, erro_a_evitar, variacao
    content = db.Column(db.Text, nullable=False)
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    # Relacionamento
    recipe = db.relationship("Recipe", back_populates="tips")

    def __repr__(self):
        return f"<Tip {self.id}: {self.type} ({self.recipe_id})>"
