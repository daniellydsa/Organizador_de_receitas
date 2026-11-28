import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, abort
from app.services.backup_service import BackupService
from app.services.export_service import ExportService

settings_bp = Blueprint("settings", __name__)

@settings_bp.route("/")
def index():
    """Tela principal de Configurações, Estatísticas e Gerenciamento de Backups (§14)."""
    stats = BackupService.get_system_stats()
    backups = BackupService.list_backups()
    return render_template("settings/index.html", stats=stats, backups=backups)

@settings_bp.route("/backup/create", methods=["POST"])
def create_backup():
    """Gera backup manual completo da biblioteca e salva em disco."""
    try:
        filename = BackupService.create_backup(tag="manual")
        flash(f'Backup gerado e salvo com sucesso: "{filename}"!', "success")
    except Exception as e:
        flash(f"Erro ao gerar backup: {str(e)}", "danger")
    return redirect(url_for("settings.index"))

@settings_bp.route("/backup/<filename>/download")
def download_backup(filename):
    """Permite baixar um arquivo de backup do servidor (§14.3)."""
    clean_name = os.path.basename(filename)
    backup_dir = BackupService.get_backup_dir()
    target = backup_dir / clean_name

    if not target.exists() or not target.is_file():
        abort(404)

    return send_file(
        target,
        mimetype="application/zip",
        as_attachment=True,
        download_name=clean_name
    )

@settings_bp.route("/backup/<filename>/restore", methods=["POST"])
def restore_backup(filename):
    """Restaura a biblioteca a partir de um backup já existente no servidor (§12.3)."""
    clean_name = os.path.basename(filename)
    backup_dir = BackupService.get_backup_dir()
    target = backup_dir / clean_name

    if not target.exists() or not target.is_file():
        abort(404)

    try:
        with open(target, "rb") as f:
            ExportService.restore_library_zip(f)
        flash(f'Biblioteca restaurada com sucesso a partir de "{clean_name}"! Um backup de segurança foi salvo antes da restauração.', "success")
    except Exception as e:
        flash(f"Falha na restauração do backup: {str(e)}", "danger")

    return redirect(url_for("settings.index"))

@settings_bp.route("/backup/upload-restore", methods=["POST"])
def upload_and_restore():
    """Recebe um arquivo ZIP enviado pelo usuário e restaura a biblioteca."""
    if "backup_file" not in request.files:
        flash("Nenhum arquivo enviado.", "danger")
        return redirect(url_for("settings.index"))

    file = request.files["backup_file"]
    if file.filename == "":
        flash("Nenhum arquivo selecionado.", "danger")
        return redirect(url_for("settings.index"))

    if not file.filename.lower().endswith(".zip"):
        flash("O arquivo de restauração deve ser um pacote .zip válido.", "danger")
        return redirect(url_for("settings.index"))

    try:
        ExportService.restore_library_zip(file.stream)
        flash("Biblioteca restaurada com sucesso a partir do arquivo enviado!", "success")
    except Exception as e:
        flash(f"Falha ao restaurar arquivo de backup: {str(e)}", "danger")

    return redirect(url_for("settings.index"))

@settings_bp.route("/backup/<filename>/delete", methods=["POST"])
def delete_backup(filename):
    """Remove um arquivo de backup do servidor."""
    success = BackupService.delete_backup(filename)
    if success:
        flash("Arquivo de backup removido com sucesso.", "info")
    else:
        flash("Arquivo de backup não encontrado.", "danger")
    return redirect(url_for("settings.index"))
