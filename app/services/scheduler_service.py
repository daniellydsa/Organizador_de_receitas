import os
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = BackgroundScheduler()

def init_scheduler(app):
    """Inicializa o agendador de tarefas periódicas (backups automáticos §14.1)."""
    # Não iniciar scheduler em testes ou quando explicitamente desativado
    if app.config.get("TESTING") or os.getenv("DISABLE_SCHEDULER") == "1":
        return

    def scheduled_daily_backup():
        with app.app_context():
            from app.services.backup_service import BackupService
            try:
                BackupService.create_backup(tag="auto-daily")
            except Exception as e:
                app.logger.error(f"Erro no backup automático agendado: {e}")

    # Agenda backup diário às 03:00 da manhã
    scheduler.add_job(
        func=scheduled_daily_backup,
        trigger=CronTrigger(hour=3, minute=0),
        id="daily_backup_job",
        name="Backup Diário da Biblioteca de Receitas",
        replace_existing=True
    )

    if not scheduler.running:
        scheduler.start()
