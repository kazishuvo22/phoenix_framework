import typer
import os
from pathlib import Path
from job_server_cli.migrations import migrate_cmd, migrate_up_cmd, migrate_down_cmd

app = typer.Typer(name="job-server")


@app.command()
def show_config():
    from job_server_core.config import settings
    print(settings.model_dump_json(indent=2))


@app.command()
def worker(
    modules: str = typer.Option(None, "--modules", "-m", help="Comma-separated list of modules to run (e.g., analytics,user-management). If not specified, runs all modules."),
    queues: str = typer.Option(None, "--queues", "-Q", help="Comma-separated list of queue names to consume from"),
    args: list[str] = typer.Argument(None)
):
    """
    Start Celery worker.
    Examples:
        job-server worker                           # Run all modules
        job-server worker --modules analytics       # Run only analytics module
        job-server worker -m analytics,payments     # Run specific modules
        job-server worker --queues high,normal      # Consume from specific queues
    """
    from job_server_core.worker import celery_app

    worker_args = ["worker", "-l", "info"]

    # Set environment variable for module filtering
    if modules:
        os.environ["PHOENIX_WORKER_MODULES"] = modules
        module_list = modules.split(",")
        print(f"🔧 Worker configured for modules: {', '.join(module_list)}")
    else:
        print("🔧 Worker configured for all modules")

    # Add queue specification if provided
    if queues:
        worker_args.extend(["-Q", queues])
        print(f"📥 Consuming from queues: {queues}")

    # Add any additional arguments
    if args:
        worker_args.extend(args)

    celery_app.worker_main(worker_args)


@app.command()
def beat(args: list[str] = typer.Argument(None)):
    from job_server_core.celery_app import celery_app
    celery_app.start(["beat", "-l", "info"] + (args or []))


@app.command()
def api(host: str = typer.Option("127.0.0.1"), port: int = typer.Option(8000),
        reload: bool = typer.Option(True)):
    import uvicorn
    from job_server_core.config import settings
    uvicorn.run("job_server_api.main:app", host=host or settings.api.host,
                port=port or settings.api.port, reload=reload)


@app.command()
def migrate(module: str, message: str = typer.Option("auto migration"),
            auto: bool = typer.Option(False, "--auto")):
    """Create migration for module"""
    migrate_cmd(module, message, auto)


@app.command()
def migrate_up(module: str):
    """Upgrade database"""
    migrate_up_cmd(module)


@app.command()
def migrate_down(module: str):
    """Downgrade database"""
    migrate_down_cmd(module)


@app.command()
def new_project(
        name: str,
    docker: bool = typer.Option(None, "--docker/--no-docker", help="Include Docker files"),
    docker_compose: bool = typer.Option(None, "--docker-compose/--no-docker-compose", help="Include docker-compose.yml"),
    sample_module: bool = typer.Option(None, "--sample-module/--no-sample-module", help="Include a sample module"),
    interactive: bool = typer.Option(True, "--interactive/--no-interactive", help="Interactive mode")
):
    """
    Create a new Phoenix Framework project in src/ directory.

    Projects are always created inside src/ directory.

    This scaffolds the entire project structure including:
    - Core packages (already installed via job-server-core/api/cli)
    - Project root files (Makefile, settings.toml, etc.)
    - Docker files (optional)
    - Sample module (optional)

    Examples:
        job-server new-project my-project                    # Interactive
        job-server new-project my-project --docker           # With Docker
        job-server new-project my-project --sample-module    # With example
    """
    from job_server_cli.scaffold_project import scaffold_project

    # Check if src/name already exists
    src_dir = Path("src")
    project_path = src_dir / name

    if project_path.exists():
        print(f"❌ Error: Project already exists at src/{name}/")
        raise typer.Exit(code=1)

    # Interactive mode
    if interactive and (docker is None or docker_compose is None or sample_module is None):
        print(f"\n🚀 Creating Phoenix Framework Project: {name}")
        print(f"📁 Location: src/{name}/\n")
        if docker is None:
            docker = typer.confirm("  Include Dockerfile?", default=True)
        if docker_compose is None:
            docker_compose = typer.confirm("  Include docker-compose.yml?", default=True)
        if sample_module is None:
            sample_module = typer.confirm("  Include a sample module?", default=True)
        print("\n📋 Configuration:")
        print(f"  • Location: src/{name}/")
        print(f"  • Dockerfile: {'✓' if docker else '✗'}")
        print(f"  • docker-compose.yml: {'✓' if docker_compose else '✗'}")
        print(f"  • Sample module: {'✓' if sample_module else '✗'}")

        if not typer.confirm("\nProceed with project creation?", default=True):
            print("❌ Cancelled")
            raise typer.Exit(code=0)

    # Set defaults
    if docker is None: docker = True
    if docker_compose is None: docker_compose = True
    if sample_module is None: sample_module = True
    try:
        scaffold_project(
            name=name,
            include_docker=docker,
            include_docker_compose=docker_compose,
            include_sample_module=sample_module
        )
    except FileExistsError as e:
        print(f"❌ Error: {e}")
        raise typer.Exit(code=1)
    except Exception as e:
        print(f"❌ Error creating project: {e}")
        raise typer.Exit(code=1)


@app.command()
def list_modules(
    available: bool = typer.Option(False, "--available", "-a", help="Show all modules in workspace (installed or not)"),
    project: str = typer.Option(None, "--project", "-p", help="Project directory to scan")
):
    """
    List Phoenix job modules.

    By default, shows installed modules.
    Use --available to show all modules in the workspace.
    Examples:
        job-server list-modules                  # Show installed modules
        job-server list-modules --available      # Show all modules (installed or not)
        job-server list-modules -a -p my-project # Show modules in specific project
    """
    if available:
        _list_available_modules(project)
    else:
        _list_installed_modules()


def _list_installed_modules():
    """List modules that are currently installed"""
    import importlib.metadata

    print("\n📦 Installed Phoenix Modules:\n")
    try:
        all_entry_points = importlib.metadata.entry_points()

        if hasattr(all_entry_points, 'select'):
            entry_points = all_entry_points.select(group="job_server.jobs")
        else:
            entry_points = all_entry_points.get("job_server.jobs", [])

        modules = list(entry_points)
        if not modules:
            print("  ⚠️  No modules installed.")
            print("     Run 'job-server list-modules --available' to see available modules.")
            print("     Run 'job-server new-module my-module' to create one.\n")
            return

        for idx, entry in enumerate(modules, 1):
            print(f"  {idx}. {entry.name} ✓")
            print(f"     Module: {entry.value}")
            print(f"     Status: Installed")
            print()

        print(f"Total: {len(modules)} installed module(s)\n")

        print("💡 Usage:")
        print(f"  Run all:          job-server worker")
        print(f"  Run specific:     job-server worker --modules {modules[0].name}")
        if len(modules) > 1:
            print(f"  Run multiple:     job-server worker --modules {modules[0].name},{modules[1].name}")
        print()

    except Exception as e:
        print(f"  ❌ Error: {e}\n")


def _list_available_modules(project_name: str = None):
    """List all modules available in the workspace (installed or not)"""
    from job_server_cli.utils import detect_phoenix_projects
    import importlib.metadata

    print("\n📦 Available Phoenix Modules:\n")

    # Get installed modules for status checking
    installed_modules = set()
    try:
        all_entry_points = importlib.metadata.entry_points()
        if hasattr(all_entry_points, 'select'):
            entry_points = all_entry_points.select(group="job_server.jobs")
        else:
            entry_points = all_entry_points.get("job_server.jobs", [])
        installed_modules = {ep.name for ep in entry_points}
    except Exception:
        pass

    # Detect projects
    projects = detect_phoenix_projects()

    if project_name:
        if project_name in projects:
            projects = {project_name: projects[project_name]}
        else:
            print(f"  ❌ Project '{project_name}' not found.\n")
            if projects:
                print(f"Available projects: {', '.join(projects.keys())}\n")
            return

    if not projects:
        print("  ⚠️  No Phoenix projects found.")
        print("     Run 'job-server new-project my-project' to create one.\n")
        return

    total_modules = 0

    for proj_name, proj_path in projects.items():
        modules_dir = proj_path / "modules"

        if not modules_dir.exists():
            continue

        # Get all module directories
        module_dirs = [d for d in modules_dir.iterdir() if d.is_dir() and not d.name.startswith('.')]

        if not module_dirs:
            continue

        print(f"📁 Project: {proj_name} ({proj_path})\n")

        for idx, module_dir in enumerate(sorted(module_dirs), 1):
            module_name = module_dir.name
            pyproject = module_dir / "pyproject.toml"

            if not pyproject.exists():
                continue

            # Check if installed
            is_installed = module_name in installed_modules
            status = "✓ Installed" if is_installed else "○ Not installed"

            # Read module info
            try:
                content = pyproject.read_text()

                # Extract version
                version = "unknown"
                for line in content.split('\n'):
                    if 'version' in line and '=' in line:
                        version = line.split('=')[1].strip().strip('"').strip("'")
                        break

                # Check for components
                has_api = '[project.entry-points."job_server.api"]' in content
                has_cli = '[project.scripts]' in content
                has_migrations = (module_dir / "migrations").exists()

                components = []
                components.append("Jobs")  # Always has jobs
                if has_api:
                    components.append("API")
                if has_cli:
                    components.append("CLI")
                if has_migrations:
                    components.append("Migrations")

                print(f"  {idx}. {module_name}")
                print(f"     Status: {status}")
                print(f"     Version: {version}")
                print(f"     Components: {', '.join(components)}")
                print(f"     Location: {module_dir}")

                if not is_installed:
                    print(f"     Install: cd {module_dir} && uv pip install -e .")

                print()
                total_modules += 1

            except Exception as e:
                print(f"  {idx}. {module_name}")
                print(f"     Status: ❌ Error reading module info")
                print(f"     Location: {module_dir}")
                print()

        print()

    if total_modules == 0:
        print("  ⚠️  No modules found.")
        print("     Run 'job-server new-module my-module' to create one.\n")
    else:
        print(f"Total: {total_modules} module(s) available\n")

        # Show installation instructions for uninstalled modules
        uninstalled = total_modules - len(installed_modules)
        if uninstalled > 0:
            print("💡 To install all modules:")
            print("   cd src/<project-name> && make install\n")


@app.command()
def new_module(
        name: str,
        cli: bool = typer.Option(None, "--cli/--no-cli", help="Include CLI commands"),
        api: bool = typer.Option(None, "--api/--no-api", help="Include API routes"),
        migrations: bool = typer.Option(None, "--migrations/--no-migrations",
                                        help="Include database migrations"),
        project: str = typer.Option(None, "--project", "-p", help="Project directory"),
        interactive: bool = typer.Option(True, "--interactive/--no-interactive",
                                         help="Interactive mode")
):
    """
    Create a new Phoenix module with auto-registration.

    Jobs are always included (mandatory).

    Examples:
        job-server new-module analytics                       # Interactive mode
        job-server new-module analytics --cli --api           # With CLI and API
        job-server new-module analytics --project my-project  # In specific project
        job-server new-module analytics --migrations          # Include migrations
    """
    from job_server_cli.scaffold_module import scaffold_module
    from job_server_cli.utils import detect_phoenix_projects, select_project

    # Detect available Phoenix projects
    projects = detect_phoenix_projects()

    # Determine target project
    target_project = None

    if project:
        # User specified project via --project flag
        if project in projects:
            target_project = projects[project]
        else:
            print(f"❌ Error: Project '{project}' not found!")
            if projects:
                print(f"\nAvailable projects: {', '.join(projects.keys())}")
            raise typer.Exit(code=1)
    elif projects:
        # Projects found, let user select
        if interactive:
            target_project = select_project(projects)
            if not target_project:
                print("❌ Cancelled")
                raise typer.Exit(code=0)
        else:
            # Non-interactive mode with multiple projects - error
            print("❌ Error: Multiple Phoenix projects found. Use --project to specify one.")
            print(f"\nAvailable projects: {', '.join(projects.keys())}")
            raise typer.Exit(code=1)
    else:
        # No projects found, create in current directory
        if interactive:
            create_here = typer.confirm(
                "\n⚠️  No Phoenix project detected. Create module in current directory?",
                default=True
            )
            if not create_here:
                print("\n💡 Tip: Run 'job-server new-project my-project' to create a Phoenix project first.")
                raise typer.Exit(code=0)
        target_project = Path(".")

    # Set modules directory based on target project
    if target_project:
        modules_dir = target_project / "modules"
    else:
        modules_dir = Path("modules")

    # Create modules directory if it doesn't exist
    modules_dir.mkdir(parents=True, exist_ok=True)

    module_path = modules_dir / name
    if module_path.exists():
        print(f"❌ Error: Module '{name}' already exists at {module_path}")
        raise typer.Exit(code=1)

    # Interactive mode for module options
    if interactive and (cli is None or api is None or migrations is None):
        print(f"\n📦 Creating new Phoenix module: {name}")
        if target_project and target_project != Path("."):
            print(f"📁 Target project: {target_project}")
        print("\n✓ Jobs: Always included (mandatory)")
        if cli is None:
            cli = typer.confirm("  Include CLI commands?", default=False)
        if api is None:
            api = typer.confirm("  Include API routes?", default=True)
        if migrations is None:
            migrations = typer.confirm("  Include database migrations?", default=True)

        print("\n📋 Configuration:")
        print(f"  • Jobs: ✓ (always included)")
        print(f"  • CLI: {'✓' if cli else '✗'}")
        print(f"  • API: {'✓' if api else '✗'}")
        print(f"  • Migrations: {'✓' if migrations else '✗'}")

        if not typer.confirm("\nProceed with module creation?", default=True):
            print("❌ Cancelled")
            raise typer.Exit(code=0)

    # Set defaults for non-interactive mode
    if cli is None: cli = False
    if api is None: api = True
    if migrations is None: migrations = True

    # Change to project directory before scaffolding
    original_dir = Path.cwd()
    if target_project and target_project != Path("."):
        os.chdir(target_project)

    try:
        scaffold_module(
            name=name,
            include_cli=cli,
            include_api=api,
            include_migrations=migrations
        )
    finally:
        # Return to original directory
        os.chdir(original_dir)


@app.command()
def uninstall_module(
    name: str = typer.Argument(..., help="Module name to uninstall"),
    force: bool = typer.Option(False, "--force", "-f", help="Force uninstall without confirmation")
):
    """
    Uninstall a Phoenix module.

    This removes the module from the Python environment.
    The module files remain in the modules/ directory.

    Examples:
        job-server uninstall-module analytics        # Interactive confirmation
        job-server uninstall-module analytics --force # No confirmation
    """
    import subprocess
    import importlib.metadata

    print(f"\n🗑️  Uninstalling module: {name}\n")

    # Check if module is installed
    try:
        all_entry_points = importlib.metadata.entry_points()
        if hasattr(all_entry_points, 'select'):
            entry_points = all_entry_points.select(group="job_server.jobs")
        else:
            entry_points = all_entry_points.get("job_server.jobs", [])

        module_found = False
        package_name = None

        for ep in entry_points:
            if ep.name == name:
                module_found = True
                # Get the package name from the entry point's distribution
                try:
                    package_name = ep.dist.name if hasattr(ep, 'dist') else name
                except:
                    package_name = name
                break

        if not module_found:
            print(f"  ❌ Module '{name}' is not installed.")
            print(f"\n  Use 'job-server list-modules --available' to see available modules.\n")
            raise typer.Exit(code=1)

        # Confirm uninstallation
        if not force:
            print(f"  Module: {name}")
            print(f"  Package: {package_name}")
            print(f"\n  This will remove the module from your Python environment.")
            print(f"  The module files will remain in modules/{name}/\n")

            if not typer.confirm("  Proceed with uninstallation?", default=False):
                print("\n❌ Cancelled\n")
                raise typer.Exit(code=0)

        # Uninstall using pip
        print(f"\n  Uninstalling {package_name}...")

        try:
            result = subprocess.run(
                ["uv","pip", "uninstall", package_name],
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                print(f"\n✅ Module '{name}' uninstalled successfully!\n")
                print("  💡 Note:")
                print(f"     - Module files remain in modules/{name}/")
                print(f"     - To reinstall: cd modules/{name} && uv pip install -e .")
                print(f"     - To remove files: rm -rf modules/{name}/\n")
            else:
                print(f"\n❌ Error uninstalling module:\n")
                print(result.stderr)
                raise typer.Exit(code=1)

        except FileNotFoundError:
            print(f"\n❌ Error: 'pip' command not found.")
            print("  Please ensure pip is installed and in your PATH.\n")
            raise typer.Exit(code=1)

    except Exception as e:
        if "Cancelled" not in str(e):
            print(f"\n❌ Error: {e}\n")
        raise typer.Exit(code=1)


def main():
    app()


if __name__ == "__main__":
    main()