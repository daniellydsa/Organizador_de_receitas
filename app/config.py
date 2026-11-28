import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-for-local-development")
    
    # Banco de dados SQLite
    db_path = os.getenv("DATABASE_PATH", "instance/recipes.db")
    if not os.path.isabs(db_path):
        db_path = os.path.join(BASE_DIR, db_path)
    
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{db_path}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Uploads
    upload_folder = os.getenv("UPLOAD_FOLDER", "instance/uploads")
    if not os.path.isabs(upload_folder):
        upload_folder = os.path.join(BASE_DIR, upload_folder)
    UPLOAD_FOLDER = upload_folder
    
    # Backups
    backup_folder = os.getenv("BACKUP_FOLDER", "backups")
    if not os.path.isabs(backup_folder):
        backup_folder = os.path.join(BASE_DIR, backup_folder)
    BACKUP_FOLDER = backup_folder
    
    # Limite de tamanho de upload (padrão 10MB)
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_UPLOAD_SIZE", 10 * 1024 * 1024))
    
    # Retenção de backup
    BACKUP_RETENTION_DAYS = int(os.getenv("BACKUP_RETENTION_DAYS", 30))
    
    # CSRF
    WTF_CSRF_ENABLED = True
