import re
import json
from app.models.recipe import Recipe
from app.services.recipe_service import normalize_text

class ImportService:
    @staticmethod
    def check_duplicates(title: str) -> list:
        """Verifica se já existem receitas com título similar (§11.7)."""
        if not title:
            return []
        norm = normalize_text(title)
        candidates = Recipe.query.filter(Recipe.deleted_at.is_(None)).all()
        duplicates = []
        for c in candidates:
            c_norm = normalize_text(c.title)
            if c_norm == norm or norm in c_norm or c_norm in norm:
                duplicates.append({"id": c.id, "title": c.title, "status": c.status})
        return duplicates

    @staticmethod
    def parse_json(content_str: str) -> dict:
        """Interpreta arquivo JSON conforme especificação oficial (§11.3)."""
        try:
            data = json.loads(content_str)
        except json.JSONDecodeError as e:
            raise ValueError(f"Sintaxe JSON inválida: {str(e)}")

        if not isinstance(data, dict):
            raise ValueError("O JSON deve conter um objeto raiz com os dados da receita.")

        title = (data.get("title") or "").strip()
        if not title:
            raise ValueError("O campo 'title' é obrigatório no JSON.")

        # Rendimento
        yield_data = data.get("yield") or {}
        yield_qty = yield_data.get("quantity") if isinstance(yield_data, dict) else None
        yield_unit = yield_data.get("unit") if isinstance(yield_data, dict) else None

        # Tempos
        times_data = data.get("times") or {}
        prep_min = times_data.get("prep_minutes") if isinstance(times_data, dict) else None
        cook_min = times_data.get("cook_minutes") if isinstance(times_data, dict) else None
        rest_min = times_data.get("rest_minutes") if isinstance(times_data, dict) else None

        # Fonte
        source_data = data.get("source") or {}
        source_type = source_data.get("type") if isinstance(source_data, dict) else None
        source_url = source_data.get("url") if isinstance(source_data, dict) else None
        source_author = source_data.get("author") if isinstance(source_data, dict) else None

        # Ingredientes
        ingredients = []
        for ing in data.get("ingredients", []):
            if isinstance(ing, dict) and ing.get("name"):
                ingredients.append({
                    "group_name": ing.get("group") or ing.get("group_name") or None,
                    "quantity": ing.get("quantity"),
                    "unit": ing.get("unit") or None,
                    "name": str(ing.get("name")).strip(),
                    "notes": ing.get("notes") or ing.get("notes") or None
                })

        # Passos
        steps = []
        for stp in data.get("steps", []):
            if isinstance(stp, dict):
                inst = stp.get("text") or stp.get("instructions") or ""
                if inst:
                    steps.append({
                        "title": stp.get("title") or None,
                        "instructions": inst.strip(),
                        "duration_minutes": stp.get("duration_minutes"),
                        "temperature": stp.get("temperature"),
                        "temperature_unit": stp.get("temperature_unit") or "C",
                        "notes": stp.get("notes") or None
                    })

        # Dicas
        tips = []
        for tp in data.get("tips", []):
            if isinstance(tp, dict):
                content = tp.get("text") or tp.get("content") or ""
                if content:
                    tips.append({
                        "type": tp.get("type") or "dica",
                        "content": content.strip()
                    })

        # Tags
        tags = []
        for t in data.get("tags", []):
            if isinstance(t, str) and t.strip():
                tags.append(t.strip())

        return {
            "title": title,
            "description": (data.get("description") or "").strip() or None,
            "category_name": data.get("category") or None,
            "yield_quantity": yield_qty,
            "yield_unit": yield_unit,
            "prep_minutes": prep_min,
            "cook_minutes": cook_min,
            "rest_minutes": rest_min,
            "difficulty": data.get("difficulty") or None,
            "status": data.get("status") or "nao_testada",
            "favorite": bool(data.get("favorite", False)),
            "source_type": source_type,
            "source_url": source_url,
            "source_author": source_author,
            "parent_recipe_id": data.get("parent_recipe_id") or None,
            "tags": tags,
            "ingredients": ingredients,
            "steps": steps,
            "tips": tips,
            "unclassified_text": None,
            "format": "JSON"
        }

    @staticmethod
    def parse_markdown(content_str: str) -> dict:
        """Interpreta arquivo Markdown estruturado (§11.5)."""
        lines = content_str.splitlines()
        title = ""
        description = ""
        category_name = None
        tags = []
        yield_quantity = None
        yield_unit = None
        prep_minutes = None
        cook_minutes = None
        source_text = None

        ingredients = []
        steps = []
        tips = []
        unclassified = []

        current_section = None
        current_group = None

        # Regex para ingredientes em lista (ex: "- 100 g de cenoura descascada", "- 1 ovo")
        ing_pattern = re.compile(r"^[-*]\s*(?:(\d+(?:[.,]\d+)?)\s*([a-zA-ZçãõáéíóúâêôÇÃÕÁÉÍÓÚÂÊÔ°]+)?(?:\s+de)?\s+)?(.+)$", re.IGNORECASE)

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue

            # Título H1 (# Título)
            if line_str.startswith("# ") and not line_str.startswith("## "):
                title = line_str[2:].strip()
                continue

            # Seções H2 (## Nome da Seção)
            if line_str.startswith("## "):
                sec_header = normalize_text(line_str[3:].strip())
                current_group = None
                if "descricao" in sec_header:
                    current_section = "description"
                elif "categoria" in sec_header:
                    current_section = "category"
                elif "tag" in sec_header:
                    current_section = "tags"
                elif "rendimento" in sec_header:
                    current_section = "yield"
                elif "tempo de preparo" in sec_header:
                    current_section = "prep_time"
                elif "tempo de forno" in sec_header or "tempo de cozimento" in sec_header or "tempo total" in sec_header:
                    current_section = "cook_time"
                elif "ingrediente" in sec_header:
                    current_section = "ingredients"
                elif "modo de preparo" in sec_header or "preparo" in sec_header:
                    current_section = "steps"
                elif "dica" in sec_header:
                    current_section = "tips"
                elif "fonte" in sec_header or "origem" in sec_header:
                    current_section = "source"
                else:
                    current_section = "unknown"
                    unclassified.append(line_str)
                continue

            # Subgrupos H3 (### Nome do Grupo / Passo)
            if line_str.startswith("### "):
                sub_header = line_str[4:].strip()
                if current_section == "ingredients":
                    current_group = sub_header
                elif current_section == "steps":
                    # Pode ser título do passo (ex: '### 1. Preparar a massa')
                    step_title = re.sub(r"^\d+[\.\)]\s*", "", sub_header)
                    steps.append({
                        "title": step_title,
                        "instructions": "",
                        "duration_minutes": None,
                        "temperature": None,
                        "temperature_unit": "C",
                        "notes": None
                    })
                continue

            # Processar conteúdo conforme a seção ativa
            if current_section == "description":
                description += (" " + line_str if description else line_str)
            elif current_section == "category":
                category_name = line_str
            elif current_section == "tags":
                tags.extend([t.strip() for t in line_str.split(",") if t.strip()])
            elif current_section == "yield":
                # Extrair número e unidade se possível
                match = re.match(r"^(\d+(?:[.,]\d+)?)\s*(.*)$", line_str)
                if match:
                    try:
                        yield_quantity = float(match.group(1).replace(",", "."))
                        yield_unit = match.group(2).strip() or None
                    except ValueError:
                        yield_unit = line_str
                else:
                    yield_unit = line_str
            elif current_section == "prep_time":
                num_match = re.search(r"(\d+)", line_str)
                if num_match:
                    prep_minutes = int(num_match.group(1))
            elif current_section == "cook_time":
                num_match = re.search(r"(\d+)", line_str)
                if num_match:
                    cook_minutes = int(num_match.group(1))
            elif current_section == "source":
                source_text = line_str
            elif current_section == "ingredients":
                match = ing_pattern.match(line_str)
                if match:
                    qty_str, unit_str, name_str = match.groups()
                    qty = float(qty_str.replace(",", ".")) if qty_str else None
                    unit = unit_str.strip() if unit_str else None
                    ingredients.append({
                        "group_name": current_group,
                        "quantity": qty,
                        "unit": unit,
                        "name": name_str.strip(),
                        "notes": None
                    })
                else:
                    # Linha sem marcador de lista
                    ingredients.append({
                        "group_name": current_group,
                        "quantity": None,
                        "unit": None,
                        "name": line_str,
                        "notes": None
                    })
            elif current_section == "steps":
                # Se for número de lista ou continuidade de passo anterior
                if steps and steps[-1]["instructions"] == "":
                    steps[-1]["instructions"] = line_str
                else:
                    step_text = re.sub(r"^\d+[\.\)]\s*", "", line_str)
                    steps.append({
                        "title": None,
                        "instructions": step_text,
                        "duration_minutes": None,
                        "temperature": None,
                        "temperature_unit": "C",
                        "notes": None
                    })
            elif current_section == "tips":
                tip_text = re.sub(r"^[-*]\s*", "", line_str)
                tips.append({
                    "type": "dica",
                    "content": tip_text
                })
            else:
                unclassified.append(line_str)

        if not title:
            # Fallback para primeira linha não vazia
            for l in lines:
                if l.strip():
                    title = re.sub(r"^[#\s]+", "", l.strip())
                    break
            if not title:
                title = "Receita Importada (Sem título)"

        return {
            "title": title,
            "description": description or None,
            "category_name": category_name,
            "yield_quantity": yield_quantity,
            "yield_unit": yield_unit,
            "prep_minutes": prep_minutes,
            "cook_minutes": cook_minutes,
            "rest_minutes": None,
            "difficulty": None,
            "status": "nao_testada",
            "favorite": False,
            "source_type": "markdown",
            "source_url": None,
            "source_author": source_text,
            "tags": tags,
            "ingredients": ingredients,
            "steps": steps,
            "tips": tips,
            "unclassified_text": "\n".join(unclassified) if unclassified else None,
            "format": "Markdown"
        }

    @staticmethod
    def parse_plain_text(content_str: str) -> dict:
        """Interpretação heurística de texto livre colado (§11.6)."""
        lines = [l.strip() for l in content_str.splitlines() if l.strip()]
        if not lines:
            raise ValueError("O texto colado está vazio.")

        title = lines[0]
        ingredients = []
        steps = []
        tips = []
        unclassified = []

        mode = "header"
        for line in lines[1:]:
            norm_line = normalize_text(line)
            # Verifica se a linha parece um cabeçalho de seção (curta e com marcador ou dois pontos)
            is_header_line = (len(line.split()) <= 4) and (
                line.endswith(":") or
                line.startswith("#") or
                line.isupper() or
                norm_line in ["ingredientes", "ingrediente", "modo de preparo", "modo de fazer", "preparo", "como fazer", "dicas", "dica", "observacoes"]
            )
            if is_header_line:
                if "ingrediente" in norm_line:
                    mode = "ingredients"
                    continue
                elif "preparo" in norm_line or "fazer" in norm_line:
                    mode = "steps"
                    continue
                elif "dica" in norm_line or "observac" in norm_line:
                    mode = "tips"
                    continue

            if mode == "ingredients":
                clean = re.sub(r"^[-*•]\s*", "", line)
                ingredients.append({
                    "group_name": None,
                    "quantity": None,
                    "unit": None,
                    "name": clean,
                    "notes": None
                })
            elif mode == "steps":
                clean = re.sub(r"^\d+[\.\)]\s*", "", line)
                steps.append({
                    "title": None,
                    "instructions": clean,
                    "duration_minutes": None,
                    "temperature": None,
                    "temperature_unit": "C",
                    "notes": None
                })
            elif mode == "tips":
                clean = re.sub(r"^[-*•]\s*", "", line)
                tips.append({
                    "type": "dica",
                    "content": clean
                })
            else:
                unclassified.append(line)

        return {
            "title": title,
            "description": None,
            "category_name": None,
            "yield_quantity": None,
            "yield_unit": None,
            "prep_minutes": None,
            "cook_minutes": None,
            "rest_minutes": None,
            "difficulty": None,
            "status": "nao_testada",
            "favorite": False,
            "source_type": "texto_colado",
            "source_url": None,
            "source_author": None,
            "tags": [],
            "ingredients": ingredients,
            "steps": steps,
            "tips": tips,
            "unclassified_text": "\n".join(unclassified) if unclassified else None,
            "format": "Texto Simples"
        }
