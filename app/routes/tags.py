from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from app.services.tag_service import TagService

tags_bp = Blueprint("tags", __name__)

@tags_bp.route("/")
def list_tags():
    tags_with_counts = TagService.list_all_with_counts()
    return render_template("tags/list.html", tags_data=tags_with_counts)

@tags_bp.route("/", methods=["POST"])
def create_tag():
    name = request.form.get("name")
    color = request.form.get("color", "#28a745")

    try:
        TagService.create_tag(name=name, color=color)
        flash("Tag criada com sucesso!", "success")
    except ValueError as e:
        flash(str(e), "danger")
    except Exception as e:
        flash(f"Erro ao criar tag: {str(e)}", "danger")

    return redirect(url_for("tags.list_tags"))

@tags_bp.route("/<int:id>/edit", methods=["POST"])
def edit_tag(id):
    name = request.form.get("name")
    color = request.form.get("color")

    try:
        TagService.update_tag(tag_id=id, name=name, color=color)
        flash("Tag atualizada com sucesso!", "success")
    except ValueError as e:
        flash(str(e), "danger")
    except Exception as e:
        flash(f"Erro ao atualizar tag: {str(e)}", "danger")

    return redirect(url_for("tags.list_tags"))

@tags_bp.route("/<int:id>/delete", methods=["POST"])
def delete_tag(id):
    try:
        TagService.delete_tag(tag_id=id)
        flash("Tag excluída com sucesso. As receitas vinculadas foram preservadas.", "info")
    except ValueError as e:
        flash(str(e), "danger")
    except Exception as e:
        flash(f"Erro ao excluir tag: {str(e)}", "danger")

    return redirect(url_for("tags.list_tags"))

@tags_bp.route("/api/all", methods=["GET"])
def api_list_tags():
    tags = TagService.list_all()
    return jsonify([{"id": t.id, "name": t.name, "color": t.color} for t in tags])
