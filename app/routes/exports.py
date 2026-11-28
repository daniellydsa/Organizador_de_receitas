import io
import json
from datetime import datetime, timezone
from flask import Blueprint, Response, send_file, request, redirect, url_for, flash, abort, jsonify
from app.services.export_service import ExportService
from app.services.recipe_service import RecipeService

exports_bp = Blueprint("exports", __name__)

@exports_bp.route("/recipe/<id>/json")
def export_recipe_json(id):
    """Exporta receita individual em JSON (§12.1)."""
    recipe = RecipeService.get_by_id(id)
    if not recipe:
        abort(404)

    data = ExportService.export_recipe_json(recipe)
    filename = f"receita_{recipe.id[:8]}.json"

    return Response(
        json.dumps(data, indent=2, ensure_ascii=False),
        mimetype="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@exports_bp.route("/recipe/<id>/markdown")
def export_recipe_markdown(id):
    """Exporta receita individual em Markdown (§12.1)."""
    recipe = RecipeService.get_by_id(id)
    if not recipe:
        abort(404)

    md_content = ExportService.export_recipe_markdown(recipe)
    filename = f"receita_{recipe.id[:8]}.md"

    return Response(
        md_content,
        mimetype="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

@exports_bp.route("/recipe/<id>/zip")
def export_recipe_zip(id):
    """Exporta receita individual com imagens em ZIP (§12.1)."""
    recipe = RecipeService.get_by_id(id)
    if not recipe:
        abort(404)

    zip_buffer = ExportService.export_recipe_zip(recipe)
    filename = f"receita_{recipe.id[:8]}.zip"

    return send_file(
        zip_buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name=filename
    )

@exports_bp.route("/all")
def export_all():
    """Exporta biblioteca completa em pacote ZIP com banco, imagens e metadados (§12.2)."""
    zip_buffer = ExportService.export_library_zip()
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    filename = f"backup-receitas-{date_str}.zip"

    return send_file(
        zip_buffer,
        mimetype="application/zip",
        as_attachment=True,
        download_name=filename
    )

@exports_bp.route("/restore", methods=["POST"])
def restore_backup():
    """Restaura biblioteca a partir de pacote ZIP (§12.3)."""
    if "backup_file" not in request.files:
        flash("Nenhum arquivo de backup enviado.", "danger")
        return redirect(url_for("settings.index"))

    file = request.files["backup_file"]
    if not file or file.filename == "":
        flash("Nenhum arquivo selecionado.", "danger")
        return redirect(url_for("settings.index"))

    try:
        result = ExportService.restore_library_zip(file.stream)
        flash(
            f"Biblioteca restaurada com sucesso! {result['restored_recipes']} receitas, "
            f"{result['restored_categories']} categorias e {result['restored_tags']} tags restauradas. "
            f"(Backup de segurança criado: {result['safety_backup']})",
            "success"
        )
    except Exception as e:
        flash(f"Falha ao restaurar backup: {str(e)}", "danger")

    return redirect(url_for("recipes.list_recipes"))
