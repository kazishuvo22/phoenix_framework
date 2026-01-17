"""Utility functions for Phoenix CLI"""

from pathlib import Path
from typing import Dict, Optional
import typer


def detect_phoenix_projects(base_path: Path = Path(".")) -> Dict[str, Path]:
    """
    Detect Phoenix Framework projects in the workspace.
    
    Looks in:
    1. src/ directory for multiple projects (preferred location)
    2. Current directory (if it's a project)

    Returns:
        Dict mapping project names to their paths
    """
    projects = {}
    
    # Check src/ directory for multiple projects (preferred location)
    src_dir = base_path / "src"
    if src_dir.exists() and src_dir.is_dir():
        for item in src_dir.iterdir():
            if item.is_dir():
                pyproject = item / "pyproject.toml"
                if pyproject.exists():
                    # Check if it's a Phoenix project
                    try:
                        content = pyproject.read_text()
                        if "phoenix" in content.lower() or "job-server" in content.lower():
                            projects[item.name] = item
                    except Exception:
                        pass

    # Check current directory (if it's a project and we're inside src/project)
    root_pyproject = base_path / "pyproject.toml"
    if root_pyproject.exists():
        try:
            content = root_pyproject.read_text()
            if "phoenix" in content.lower() or "job-server" in content.lower():
                # If we're in src/project, use current dir name
                if base_path.parent.name == "src":
                    projects[base_path.name] = base_path
                else:
                    projects["root"] = base_path
        except Exception:
            pass

    return projects


def select_project(projects: Dict[str, Path]) -> Optional[Path]:
    """
    Let user select a project from available projects.

    Args:
        projects: Dict of project_name -> project_path

    Returns:
        Selected project path or None if cancelled
    """
    if not projects:
            return None

    if len(projects) == 1:
        # Only one project, use it
        project_name = list(projects.keys())[0]
        project_path = projects[project_name]
        use_it = typer.confirm(
            f"\n📁 Phoenix project detected: {project_name}\n"
            f"   Path: {project_path}\n"
            f"   Create module in this project?",
            default=True
        )
        return project_path if use_it else None

    # Multiple projects - show selection
    print("\n📁 Multiple Phoenix projects detected:\n")
    project_list = list(projects.items())
    for idx, (name, path) in enumerate(project_list, 1):
        print(f"  {idx}. {name} ({path})")
    print(f"  0. Create in current directory (no project)")

    while True:
        try:
            choice = typer.prompt("\nSelect project (number)", type=int)
            if choice == 0:
                return Path(".")
            elif 1 <= choice <= len(project_list):
                return project_list[choice - 1][1]
            else:
                print(f"❌ Invalid choice. Please enter 0-{len(project_list)}")
        except (ValueError, typer.Abort):
            return None


def get_project_name_from_path(project_path: Path) -> str:
    """Get a display name for a project from its path"""
    if project_path == Path("."):
        return "current directory"
    return project_path.name
