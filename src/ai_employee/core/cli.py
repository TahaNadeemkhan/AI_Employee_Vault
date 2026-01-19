import typer
import os
import logging
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

from ai_employee.utils.vault import VaultManager
from ai_employee.core.orchestrator import Orchestrator, OrchestratorConfig

app = typer.Typer(help="AI Employee CLI - Your Autonomous Digital FTE")
run_app = typer.Typer(help="Run AI Employee services")
app.add_typer(run_app, name="run")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("ai-employee")

def validate_config() -> bool:
    """
    Validates that the environment is correctly configured.
    """
    env_path = Path(".env")
    if not env_path.exists():
        logger.error("No .env file found in current directory.")
        logger.info("Please create one from config/.env.example")
        return False

    load_dotenv(override=True)
    
    mandatory_keys = ["VAULT_PATH"]
    missing_keys = [key for key in mandatory_keys if not os.getenv(key)]
    
    if missing_keys:
        logger.error(f"Missing mandatory environment variables: {', '.join(missing_keys)}")
        return False

    vault_path = os.getenv("VAULT_PATH")
    manager = VaultManager(Path(vault_path))
    if not manager.check_health():
        logger.error(f"Vault at {vault_path} is not healthy.")
        logger.info("Check if all folders exist and you have write permissions.")
        logger.info("Run 'ai-employee init' to fix missing folders.")
        return False
        
    return True

@app.command()
def init(
    path: Optional[str] = typer.Option(None, "--path", "-p", help="Path to the Obsidian Vault")
):
    """
    Initialize the Obsidian Vault directory structure.
    """
    vault_path_str = path or os.getenv("VAULT_PATH")
    if not vault_path_str:
        typer.echo("Error: VAULT_PATH not provided via --path or .env", err=True)
        raise typer.Exit(code=1)
    
    vault_path = Path(vault_path_str)
    manager = VaultManager(vault_path)
    manager.initialize_vault()
    typer.echo(f"Vault initialized at {vault_path}")

@run_app.command("orchestrator")
def run_orchestrator():
    """
    Start the main Orchestrator (The Brain).
    """
    if not validate_config():
        raise typer.Exit(code=1)
        
    vault_path = Path(os.getenv("VAULT_PATH"))
    config = OrchestratorConfig(
        vault_path=vault_path,
        check_interval=int(os.getenv("CHECK_INTERVAL", "60")),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        processing_mode=os.getenv("PROCESSING_MODE", "bonsai")
    )
    
    logger.info("Starting Orchestrator...")
    orchestrator = Orchestrator(config)
    orchestrator.run()

@run_app.command("watcher")
def run_watcher(
    type: str = typer.Argument(..., help="Type of watcher: filesystem, gmail, whatsapp")
):
    """
    Start a specific watcher service.
    """
    if not validate_config():
        raise typer.Exit(code=1)

    vault_path = os.getenv("VAULT_PATH")
    
    if type == "filesystem":
        from ai_employee.watchers.filesystem_watcher import FileSystemWatcher
        logger.info("Starting FileSystem Watcher...")
        watcher = FileSystemWatcher(vault_path)
        watcher.run()
    elif type == "gmail":
        from ai_employee.watchers.gmail_watcher import GmailWatcher
        logger.info("Starting Gmail Watcher...")
        credentials = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials.json")
        watcher = GmailWatcher(vault_path, credentials)
        watcher.run()
    elif type == "whatsapp":
        from ai_employee.watchers.whatsapp_watcher import WhatsAppWatcher
        logger.info("Starting WhatsApp Watcher...")
        watcher = WhatsAppWatcher(vault_path)
        watcher.run()
    else:
        typer.echo(f"Unknown watcher type: {type}")
        raise typer.Exit(code=1)

if __name__ == "__main__":
    app()
