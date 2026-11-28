"""
Script para semear categorias e tags culinárias iniciais no banco de dados (§6.1 e §7.1).
"""
import sys
import os

# Adicionar pasta raiz ao path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from run import app
from app.extensions import db
from app.services.category_service import CategoryService
from app.services.tag_service import TagService

INITIAL_CATEGORIES = [
    {
        "name": "Doces",
        "description": "Receitas doces e sobremesas",
        "subcategories": ["Bolos", "Tortas", "Sobremesas", "Biscoitos"]
    },
    {
        "name": "Salgados",
        "description": "Lanches e pratos salgados",
        "subcategories": ["Lanches", "Tortas salgadas", "Massas"]
    },
    {
        "name": "Refeições",
        "description": "Pratos para almoço e jantar",
        "subcategories": ["Almoço", "Jantar", "Acompanhamentos"]
    },
    {
        "name": "Bebidas",
        "description": "Sucos, cafés, chás e drinques",
        "subcategories": []
    },
    {
        "name": "Pães",
        "description": "Pães caseiros, artesanais e rápidos",
        "subcategories": []
    },
    {
        "name": "Molhos",
        "description": "Molhos para massas, saladas e carnes",
        "subcategories": []
    }
]

INITIAL_TAGS = [
    {"name": "Fácil", "color": "#28a745"},
    {"name": "Rápida", "color": "#17a2b8"},
    {"name": "Econômica", "color": "#ffc107"},
    {"name": "Pequena porção", "color": "#6c757d"},
    {"name": "Air fryer", "color": "#fd7e14"},
    {"name": "Forno", "color": "#d63384"},
    {"name": "Micro-ondas", "color": "#6f42c1"},
    {"name": "Congelável", "color": "#0dcaf0"},
    {"name": "Sem lactose", "color": "#20c997"},
    {"name": "Sem glúten", "color": "#198754"}
]

def seed():
    with app.app_context():
        print("Semeando categorias iniciais...")
        for cat_data in INITIAL_CATEGORIES:
            try:
                parent = CategoryService.create_category(
                    name=cat_data["name"],
                    description=cat_data["description"]
                )
                print(f"  + Categoria criada: {parent.name}")
                for sub_name in cat_data["subcategories"]:
                    sub = CategoryService.create_category(
                        name=sub_name,
                        parent_id=parent.id
                    )
                    print(f"    - Subcategoria criada: {sub.name}")
            except ValueError as e:
                print(f"  - Categoria já existe ou ignorada: {e}")

        print("\nSemeando tags iniciais...")
        for tag_data in INITIAL_TAGS:
            try:
                tag = TagService.create_tag(
                    name=tag_data["name"],
                    color=tag_data["color"]
                )
                print(f"  + Tag criada: {tag.name}")
            except ValueError as e:
                print(f"  - Tag já existe ou ignorada: {e}")

        print("\nSemeadura concluída com sucesso!")

if __name__ == "__main__":
    seed()
