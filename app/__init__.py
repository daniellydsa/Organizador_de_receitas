import os
from flask import Flask, render_template
from sqlalchemy import event
from sqlalchemy.engine import Engine
from dotenv import load_dotenv

from app.config import Config
from app.extensions import db, migrate, csrf
from app import models  # noqa: F401

# Ativar PRAGMA foreign_keys=ON no SQLite obrigatoriamente (§2.3)
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

def create_app(config_class=Config):
    load_dotenv()
    
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Garantir existência das pastas instance, uploads e backups
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "recipes"), exist_ok=True)
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "steps"), exist_ok=True)
    os.makedirs(app.config["BACKUP_FOLDER"], exist_ok=True)
    os.makedirs(os.path.dirname(app.config["SQLALCHEMY_DATABASE_URI"].replace("sqlite:///", "")), exist_ok=True)

    # Inicializar extensões
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)


    # Registrar Blueprints
    from app.routes.main import main_bp
    from app.routes.recipes import recipes_bp
    from app.routes.categories import categories_bp
    from app.routes.tags import tags_bp
    from app.routes.uploads import uploads_bp
    from app.routes.imports import imports_bp
    from app.routes.exports import exports_bp
    from app.routes.settings import settings_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(recipes_bp, url_prefix="/recipes")
    app.register_blueprint(categories_bp, url_prefix="/categories")
    app.register_blueprint(tags_bp, url_prefix="/tags")
    app.register_blueprint(uploads_bp, url_prefix="/uploads")
    app.register_blueprint(imports_bp, url_prefix="/import")
    app.register_blueprint(exports_bp, url_prefix="/export")
    app.register_blueprint(settings_bp, url_prefix="/settings")

    # Tratamento global de erros (§22.7)
    @app.errorhandler(400)
    def bad_request(e):
        return render_template("errors/400.html", error=str(e)), 400

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template("errors/500.html"), 500

    return app
