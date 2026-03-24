// Enterprise CRM JavaScript

document.addEventListener("DOMContentLoaded", function () {
    // Sidebar toggle
    const sidebarToggle = document.getElementById("sidebarToggle");
    const sidebar = document.getElementById("sidebar");
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener("click", function () {
            sidebar.classList.toggle("collapsed");
            sidebar.classList.toggle("show");
        });
    }

    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll(".alert-dismissible");
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            bsAlert.close();
        }, 5000);
    });

    // Clickable table rows
    document.querySelectorAll("tr[data-href]").forEach(function (row) {
        row.addEventListener("click", function () {
            window.location.href = this.dataset.href;
        });
    });

    // Formset management - add new item row
    const addItemBtn = document.getElementById("add-item");
    if (addItemBtn) {
        addItemBtn.addEventListener("click", function () {
            const formset = document.getElementById("formset-container");
            const totalForms = document.querySelector(
                '[name$="-TOTAL_FORMS"]'
            );
            const formCount = parseInt(totalForms.value);
            const emptyForm = document.getElementById("empty-form");
            if (emptyForm) {
                const newForm = emptyForm.innerHTML.replace(
                    /__prefix__/g,
                    formCount
                );
                const div = document.createElement("div");
                div.classList.add("formset-row", "border-bottom", "pb-3", "mb-3");
                div.innerHTML = newForm;
                formset.appendChild(div);
                totalForms.value = formCount + 1;
            }
        });
    }

    // Auto-fill unit price when product is selected
    document.querySelectorAll('select[name$="-product"]').forEach(function (select) {
        select.addEventListener("change", function () {
            const option = this.selectedOptions[0];
            if (option && option.dataset.price) {
                const row = this.closest(".formset-row, .row");
                const priceInput = row
                    ? row.querySelector('input[name$="-unit_price"]')
                    : null;
                if (priceInput && !priceInput.value) {
                    priceInput.value = option.dataset.price;
                }
            }
        });
    });

    // Confirm delete actions
    document.querySelectorAll(".confirm-delete").forEach(function (btn) {
        btn.addEventListener("click", function (e) {
            if (!confirm("Are you sure you want to delete this? This action cannot be undone.")) {
                e.preventDefault();
            }
        });
    });
});
