"""CLI commands for hello-world module"""

import typer
from job_server_core.module_registry import module_registry

app = typer.Typer(name="hello-world")


@app.command()
def hello(name: str = "World"):
    """Say hello"""
    print(f"Hello, {name} from hello-world CLI!")


@app.command()
def info():
    """Show module information"""
    datasources = module_registry.list_module_datasources("hello_world")
    config = module_registry.get_module_config("hello_world")
    
    print(f"Module: hello-world")
    print(f"Datasources: {datasources}")
    print(f"Custom settings: {config.get('custom', {})}")


def main():
    app()


if __name__ == "__main__":
    main()
