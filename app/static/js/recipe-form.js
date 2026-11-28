/**
 * Gerenciador de formulário dinâmico de receitas (§10)
 * Permite adicionar, remover, duplicar e reordenar ingredientes, passos e dicas
 * Serializa os dados antes do envio e previne perda de alterações não salvas.
 */

let formIsDirty = false;

document.addEventListener("DOMContentLoaded", function () {
    const recipeForm = document.getElementById("recipeForm");
    if (!recipeForm) return;

    // Detectar alterações no formulário para aviso de saída (§10.5)
    recipeForm.addEventListener("input", () => { formIsDirty = true; });
    recipeForm.addEventListener("change", () => { formIsDirty = true; });

    window.addEventListener("beforeunload", function (e) {
        if (formIsDirty) {
            e.preventDefault();
            e.returnValue = "Você tem alterações não salvas. Deseja realmente sair?";
            return e.returnValue;
        }
    });

    // Submissão do formulário
    recipeForm.addEventListener("submit", function (e) {
        const titleInput = document.getElementById("title");
        if (!titleInput.value.trim()) {
            e.preventDefault();
            titleInput.classList.add("is-invalid");
            titleInput.focus();
            alert("O título da receita é obrigatório.");
            return;
        }

        // Serializar dados para o input oculto 'recipe_data'
        const payload = serializeRecipeForm();
        document.getElementById("recipe_data").value = JSON.stringify(payload);
        formIsDirty = false; // Permite envio sem acionar beforeunload
    });

    // Configurar botões de adicionar
    document.getElementById("btnAddIngredient").addEventListener("click", () => addIngredientRow());
    document.getElementById("btnAddStep").addEventListener("click", () => addStepRow());
    document.getElementById("btnAddTip").addEventListener("click", () => addTipRow());

    // Configurar estilo e adição inline de tags (§7.3)
    initTagCheckboxes();
    const btnInlineTag = document.getElementById("btnInlineAddTag");
    const inputInlineTag = document.getElementById("inlineNewTagName");
    if (btnInlineTag && inputInlineTag) {
        btnInlineTag.addEventListener("click", () => addInlineTag(inputInlineTag));
        inputInlineTag.addEventListener("keypress", (e) => {
            if (e.key === "Enter") {
                e.preventDefault();
                addInlineTag(inputInlineTag);
            }
        });
    }

    // Se estiver em modo edição ou se já existirem dados pré-carregados no DOM
    initExistingRows();
});

// Serializa todos os blocos do formulário
function serializeRecipeForm() {
    const payload = {
        title: document.getElementById("title").value.trim(),
        description: document.getElementById("description").value.trim(),
        category_id: document.getElementById("category_id").value || null,
        parent_recipe_id: document.getElementById("parent_recipe_id") ? (document.getElementById("parent_recipe_id").value || null) : null,
        yield_quantity: document.getElementById("yield_quantity").value || null,
        yield_unit: document.getElementById("yield_unit").value.trim() || null,
        prep_minutes: document.getElementById("prep_minutes").value || null,
        cook_minutes: document.getElementById("cook_minutes").value || null,
        rest_minutes: document.getElementById("rest_minutes").value || null,
        difficulty: document.getElementById("difficulty").value || null,
        status: document.getElementById("status").value || "nao_testada",
        favorite: document.getElementById("favorite").checked,
        source_type: document.getElementById("source_type").value || null,
        source_url: document.getElementById("source_url").value.trim() || null,
        source_author: document.getElementById("source_author").value.trim() || null,
        tags: [],
        ingredients: [],
        steps: [],
        tips: []
    };

    // Tags selecionadas (§7)
    document.querySelectorAll(".tag-checkbox:checked").forEach((chk) => {
        payload.tags.push(chk.value);
    });

    // Ingredientes
    document.querySelectorAll(".ingredient-row").forEach((row) => {
        const name = row.querySelector(".ing-name").value.trim();
        if (name) {
            payload.ingredients.push({
                group_name: row.querySelector(".ing-group").value.trim() || null,
                quantity: row.querySelector(".ing-quantity").value || null,
                unit: row.querySelector(".ing-unit").value.trim() || null,
                name: name,
                notes: row.querySelector(".ing-notes").value.trim() || null
            });
        }
    });

    // Passos
    document.querySelectorAll(".step-row").forEach((row) => {
        const instructions = row.querySelector(".step-instructions").value.trim();
        if (instructions) {
            payload.steps.push({
                title: row.querySelector(".step-title").value.trim() || null,
                instructions: instructions,
                duration_minutes: row.querySelector(".step-duration").value || null,
                temperature: row.querySelector(".step-temp").value || null,
                temperature_unit: row.querySelector(".step-temp-unit").value || "C",
                notes: row.querySelector(".step-notes").value.trim() || null
            });
        }
    });

    // Dicas
    document.querySelectorAll(".tip-row").forEach((row) => {
        const content = row.querySelector(".tip-content").value.trim();
        if (content) {
            payload.tips.push({
                type: row.querySelector(".tip-type").value || "dica",
                content: content
            });
        }
    });

    return payload;
}

// INGREDIENTES
function addIngredientRow(data = {}) {
    const container = document.getElementById("ingredientsContainer");
    const template = document.getElementById("ingredientTemplate");
    const clone = template.content.cloneNode(true);
    const row = clone.querySelector(".ingredient-row");

    if (data.group_name) row.querySelector(".ing-group").value = data.group_name;
    if (data.quantity !== undefined && data.quantity !== null) row.querySelector(".ing-quantity").value = data.quantity;
    if (data.unit) row.querySelector(".ing-unit").value = data.unit;
    if (data.name) row.querySelector(".ing-name").value = data.name;
    if (data.notes) row.querySelector(".ing-notes").value = data.notes;

    bindRowActions(row, container, updateIngredientNumbers);
    container.appendChild(row);
    updateIngredientNumbers();
    formIsDirty = true;
}

function updateIngredientNumbers() {
    const rows = document.querySelectorAll("#ingredientsContainer .ingredient-row");
    rows.forEach((row, index) => {
        const numSpan = row.querySelector(".ing-num");
        if (numSpan) numSpan.textContent = index + 1;
    });
}

// PASSOS
function addStepRow(data = {}) {
    const container = document.getElementById("stepsContainer");
    const template = document.getElementById("stepTemplate");
    const clone = template.content.cloneNode(true);
    const row = clone.querySelector(".step-row");

    if (data.title) row.querySelector(".step-title").value = data.title;
    if (data.instructions) row.querySelector(".step-instructions").value = data.instructions;
    if (data.duration_minutes) row.querySelector(".step-duration").value = data.duration_minutes;
    if (data.temperature) row.querySelector(".step-temp").value = data.temperature;
    if (data.temperature_unit) row.querySelector(".step-temp-unit").value = data.temperature_unit;
    if (data.notes) row.querySelector(".step-notes").value = data.notes;

    bindRowActions(row, container, updateStepNumbers);
    container.appendChild(row);
    updateStepNumbers();
    formIsDirty = true;
}

function updateStepNumbers() {
    const rows = document.querySelectorAll("#stepsContainer .step-row");
    rows.forEach((row, index) => {
        const numSpan = row.querySelector(".step-num");
        if (numSpan) numSpan.textContent = `Passo ${index + 1}`;
    });
}

// DICAS
function addTipRow(data = {}) {
    const container = document.getElementById("tipsContainer");
    const template = document.getElementById("tipTemplate");
    const clone = template.content.cloneNode(true);
    const row = clone.querySelector(".tip-row");

    if (data.type) row.querySelector(".tip-type").value = data.type;
    if (data.content) row.querySelector(".tip-content").value = data.content;

    bindRowActions(row, container, updateTipNumbers);
    container.appendChild(row);
    updateTipNumbers();
    formIsDirty = true;
}

function updateTipNumbers() {
    const rows = document.querySelectorAll("#tipsContainer .tip-row");
    rows.forEach((row, index) => {
        const numSpan = row.querySelector(".tip-num");
        if (numSpan) numSpan.textContent = `#${index + 1}`;
    });
}

// Funções utilitárias de botões de linha (Subir, Descer, Duplicar, Excluir)
function bindRowActions(row, container, updateCallback) {
    // Remover
    const btnRemove = row.querySelector(".btn-remove");
    if (btnRemove) {
        btnRemove.addEventListener("click", () => {
            row.remove();
            updateCallback();
            formIsDirty = true;
        });
    }

    // Mover para cima
    const btnMoveUp = row.querySelector(".btn-move-up");
    if (btnMoveUp) {
        btnMoveUp.addEventListener("click", () => {
            const prev = row.previousElementSibling;
            if (prev) {
                container.insertBefore(row, prev);
                updateCallback();
                formIsDirty = true;
            }
        });
    }

    // Mover para baixo
    const btnMoveDown = row.querySelector(".btn-move-down");
    if (btnMoveDown) {
        btnMoveDown.addEventListener("click", () => {
            const next = row.nextElementSibling;
            if (next) {
                container.insertBefore(next, row);
                updateCallback();
                formIsDirty = true;
            }
        });
    }

    // Duplicar
    const btnDuplicate = row.querySelector(".btn-duplicate");
    if (btnDuplicate) {
        btnDuplicate.addEventListener("click", () => {
            const clone = row.cloneNode(true);
            bindRowActions(clone, container, updateCallback);
            container.insertBefore(clone, row.nextSibling);
            updateCallback();
            formIsDirty = true;
        });
    }
}

function initTagCheckboxes() {
    document.querySelectorAll(".tag-badge-wrapper").forEach(wrapper => {
        const checkbox = wrapper.querySelector(".tag-checkbox");
        const label = wrapper.querySelector(".tag-label");
        const color = label.dataset.color || "#28a745";

        const updateVisual = () => {
            if (checkbox.checked) {
                label.style.backgroundColor = color;
                label.style.borderColor = color;
                label.classList.remove("text-dark");
                label.classList.add("text-white");
            } else {
                label.style.backgroundColor = "#ffffff";
                label.style.borderColor = "#dee2e6";
                label.classList.remove("text-white");
                label.classList.add("text-dark");
            }
        };

        checkbox.addEventListener("change", updateVisual);
        updateVisual();
    });
}

function addInlineTag(input) {
    const tagName = input.value.trim();
    if (!tagName) return;

    // Verificar se já existe visualmente
    let exists = false;
    document.querySelectorAll(".tag-badge-wrapper .tag-label").forEach(l => {
        if (l.textContent.trim().toLowerCase() === tagName.toLowerCase()) {
            exists = true;
            const chk = l.previousElementSibling;
            if (chk) {
                chk.checked = true;
                chk.dispatchEvent(new Event("change"));
            }
        }
    });

    if (!exists) {
        const container = document.getElementById("tagsContainer");
        const uniqueId = "tag_new_" + Date.now();
        const wrapper = document.createElement("div");
        wrapper.className = "tag-badge-wrapper";
        wrapper.innerHTML = `
            <input class="tag-checkbox d-none" type="checkbox" name="tags" value="${tagName}" id="${uniqueId}" checked>
            <label class="badge rounded-pill p-2 px-3 tag-label border text-white" for="${uniqueId}" style="cursor: pointer; background-color: #28a745; border-color: #28a745;" data-color="#28a745">
                <i class="bi bi-tag-fill me-1"></i> ${tagName}
            </label>
        `;
        container.appendChild(wrapper);
        initTagCheckboxes();
        formIsDirty = true;
    }

    input.value = "";
}

function initExistingRows() {
    const ingContainer = document.getElementById("ingredientsContainer");
    if (ingContainer) {
        ingContainer.querySelectorAll(".ingredient-row").forEach(row => {
            bindRowActions(row, ingContainer, updateIngredientNumbers);
        });
        updateIngredientNumbers();
    }

    const stepContainer = document.getElementById("stepsContainer");
    if (stepContainer) {
        stepContainer.querySelectorAll(".step-row").forEach(row => {
            bindRowActions(row, stepContainer, updateStepNumbers);
        });
        updateStepNumbers();
    }

    const tipContainer = document.getElementById("tipsContainer");
    if (tipContainer) {
        tipContainer.querySelectorAll(".tip-row").forEach(row => {
            bindRowActions(row, tipContainer, updateTipNumbers);
        });
        updateTipNumbers();
    }
}
