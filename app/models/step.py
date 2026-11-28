from app.extensions import db

class Step(db.Model):
    __tablename__ = "steps"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    recipe_id = db.Column(db.String(36), db.ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=True)
    instructions = db.Column(db.Text, nullable=False)
    duration_minutes = db.Column(db.Integer, nullable=True)
    temperature = db.Column(db.Float, nullable=True)
    temperature_unit = db.Column(db.String(10), nullable=True, default="C")
    notes = db.Column(db.String(255), nullable=True)
    sort_order = db.Column(db.Integer, nullable=False, default=0)

    # Relacionamentos
    recipe = db.relationship("Recipe", back_populates="steps")
    images = db.relationship(
        "StepImage",
        back_populates="step",
        cascade="all, delete-orphan",
        order_by="StepImage.sort_order"
    )

    def __repr__(self):
        return f"<Step {self.id}: {self.title or self.sort_order} ({self.recipe_id})>"
