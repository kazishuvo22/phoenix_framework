"""CLI commands for x-module module"""

import typer
from job_server_core.module_registry import module_registry

app = typer.Typer(name="x-module")


@app.command()
def hello(name: str = "World"):
    """Say hello"""
    print(f"Hello, {name} from x-module CLI!")


@app.command()
def info():
    """Show module information"""
    datasources = module_registry.list_module_datasources("x_module")
    config = module_registry.get_module_config("x_module")
    
    print(f"Module: x-module")
    print(f"Datasources: {datasources}")
    print(f"Custom settings: {config.get('custom', {})}")


def main():
    app()


if __name__ == "__main__":
    main()
