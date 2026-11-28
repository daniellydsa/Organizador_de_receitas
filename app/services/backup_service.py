import os
import shutil
from datetime import datetime, timezone, timedelta
from pathlib import Path
from flask import current_app
from app.models.recipe import Recipe
from app.models.category import Category
from app.models.tag import Tag
from app.models.image import RecipeImage
from app.services.export_service import ExportService

class BackupService:
    @staticmethod
    def get_backup_dir() -> Path:
        folder = Path(current_app.config["BACKUP_FOLDER"])
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    @staticmethod
    def create_backup(tag: str = None) -> str:
        """Cria e salva um backup ZIP em disco (§12.2 e §14.1)."""
        backup_dir = BackupService.get_backup_dir()
        timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H%M%S")
        prefix = f"backup-receitas-{tag}-" if tag else "backup-receitas-"
        filename = f"{prefix}{timestamp}.zip"
        dest_path = backup_dir / filename

        zip_buf = ExportService.export_library_zip()
        with open(dest_path, "wb") as f:
            f.write(zip_buf.getbuffer())

        # Executa retenção de backups (§14.2)
        BackupService.clean_old_backups()
        return filename

    @staticmethod
    def list_backups() -> list:
        """Lista backups existentes com metadados formatados (§14.3)."""
        backup_dir = BackupService.get_backup_dir()
        backups = []

        for p in sorted(backup_dir.glob("*.zip"), key=os.path.getmtime, reverse=True):
            stat = p.stat()
            size_kb = stat.st_size / 1024
            size_str = f"{size_kb / 1024:.2f} MB" if size_kb >= 1024 else f"{size_kb:.1f} KB"
            mod_dt = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc)

            backups.append({
                "filename": p.name,
                "size_str": size_str,
                "created_at": mod_dt.strftime("%d/%m/%Y às %H:%M:%S"),
                "is_safety": p.name.startswith("pre_restore_safety")
            })

        return backups

    @staticmethod
    def clean_old_backups(retention_days: int = None):
        """Remove backups que ultrapassaram a janela de retenção (§14.2)."""
        days = retention_days or current_app.config.get("BACKUP_RETENTION_DAYS", 30)
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        backup_dir = BackupService.get_backup_dir()

        for p in backup_dir.glob("*.zip"):
            # Preserva os backups automáticos com menos de X dias
            mtime = datetime.fromtimestamp(p.stat().st_mtime, tz=timezone.utc)
            if mtime < cutoff:
                try:
                    p.unlink()
                except OSError:
                    pass

    @staticmethod
    def delete_backup(filename: str) -> bool:
        """Exclui um arquivo de backup específico com segurança."""
        backup_dir = BackupService.get_backup_dir()
        # Previne path traversal
        clean_name = os.path.basename(filename)
        target = backup_dir / clean_name
        if target.exists() and target.is_file():
            target.unlink()
            return True
        return False

    @staticmethod
    def get_system_stats() -> dict:
        """Retorna estatísticas operacionais do sistema (§14.4)."""
        total_active = Recipe.query.filter(Recipe.deleted_at.is_(None)).count()
        total_trashed = Recipe.query.filter(Recipe.deleted_at.is_not(None)).count()
        total_categories = Category.query.count()
        total_tags = Tag.query.count()
        total_images = RecipeImage.query.count()

        db_file = current_app.config["SQLALCHEMY_DATABASE_URI"].replace("sqlite:///", "")
        db_size_str = "0 KB"
        if os.path.exists(db_file):
            size_kb = os.path.getsize(db_file) / 1024
            db_size_str = f"{size_kb / 1024:.2f} MB" if size_kb >= 1024 else f"{size_kb:.1f} KB"

        upload_dir = Path(current_app.config["UPLOAD_FOLDER"])
        upload_size = 0
        if upload_dir.exists():
            for root, _, files in os.walk(upload_dir):
                for f in files:
                    upload_size += os.path.getsize(os.path.join(root, f))
        upload_size_kb = upload_size / 1024
        upload_size_str = f"{upload_size_kb / 1024:.2f} MB" if upload_size_kb >= 1024 else f"{upload_size_kb:.1f} KB"

        return {
            "total_active_recipes": total_active,
            "total_trashed_recipes": total_trashed,
            "total_categories": total_categories,
            "total_tags": total_tags,
            "total_images": total_images,
            "database_size": db_size_str,
            "uploads_size": upload_size_str,
        }
