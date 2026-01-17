"""CLI commands for my-test-module module"""

import typer
from job_server_core.module_registry import module_registry

app = typer.Typer(name="my-test-module")


@app.command()
def hello(name: str = "World"):
    """Say hello"""
    print(f"Hello, {name} from my-test-module CLI!")


@app.command()
def info():
    """Show module information"""
    datasources = module_registry.list_module_datasources("my_test_module")
    config = module_registry.get_module_config("my_test_module")
    
    print(f"Module: my-test-module")
    print(f"Datasources: {datasources}")
    print(f"Custom settings: {config.get('custom', {})}")


def main():
    app()


if __name__ == "__main__":
    main()
