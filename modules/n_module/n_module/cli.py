"""CLI commands for n_module module"""

import typer
from job_server_core.module_registry import module_registry

app = typer.Typer(name="n_module")


@app.command()
def hello(name: str = "World"):
    """Say hello"""
    print(f"Hello, {name} from n_module CLI!")


@app.command()
def info():
    """Show module information"""
    datasources = module_registry.list_module_datasources("n_module")
    config = module_registry.get_module_config("n_module")
    
    print(f"Module: n_module")
    print(f"Datasources: {datasources}")
    print(f"Custom settings: {config.get('custom', {})}")


def main():
    app()


if __name__ == "__main__":
    main()
