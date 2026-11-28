// Scripts gerais da aplicação
document.addEventListener("DOMContentLoaded", function () {
    // Auto-ocultar alertas flash após 5 segundos
    const alerts = document.querySelectorAll(".alert-dismissible");
    alerts.forEach((alert) => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) {
                bsAlert.close();
            }
        }, 5000);
    });
});
