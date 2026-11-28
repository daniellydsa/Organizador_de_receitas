import os
from dotenv import load_dotenv
from app import create_app

load_dotenv()

app = create_app()

with app.app_context():
    from app.extensions import db
    db.create_all()
    from app.models.category import Category
    if Category.query.count() == 0:
        try:
            from scripts.seed_categories import seed
            seed()
        except Exception:
            pass

from app.services.scheduler_service import init_scheduler
init_scheduler(app)

if __name__ == "__main__":
    port = int(os.getenv("APP_PORT", 5000))
    host = os.getenv("APP_HOST", "0.0.0.0")
    debug = os.getenv("FLASK_DEBUG", "1") == "1"
    
    print(f"Iniciando Sistema de Gerenciamento de Receitas em http://{host}:{port}")
    app.run(host=host, port=port, debug=debug)
