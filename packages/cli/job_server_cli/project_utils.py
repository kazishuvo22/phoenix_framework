"""Project detection and management utilities"""

from pathlib import Path
from typing import List, Optional, Dict


def find_projects(base_dir: Path = Path(".")) -> List[Dict[str, Path]]:
    """
    Find all Phoenix projects in the workspace.
    
    A project is identified by having a pyproject.toml with Phoenix Framework markers.
    
    Returns:
        List of dicts with 'name' and 'path' keys
    """
    projects = []
    
    # Check src/ directory for projects
    src_dir = base_dir / "src"
    if src_dir.exists():
        for project_dir in src_dir.iterdir():
            if project_dir.is_dir():
                pyproject = project_dir / "pyproject.toml"
                if pyproject.exists():
                    # Read pyproject.toml to verify it's a Phoenix project
                    content = pyproject.read_text()
                    if "phoenix" in content.lower() or "job-server" in content.lower():
                        projects.append({
                            "name": project_dir.name,
                            "path": project_dir
                        })
    
    # Check if current directory is a project
    root_pyproject = base_dir / "pyproject.toml"
    if root_pyproject.exists():
        content = root_pyproject.read_text()
        if "phoenix" in content.lower() or "job-server" in content.lower():
            projects.append({
                "name": base_dir.name if base_dir.name != "." else "root",
                "path": base_dir
            })
    
    return projects


def get_modules_dir(project_path: Optional[Path] = None) -> Path:
    """
    Get the modules directory for a project or root.
    
    Args:
        project_path: Path to project directory, or None for root modules
        
    Returns:
        Path to modules directory
    """
    if project_path:
        return project_path / "modules"
    else:
        return Path("modules")


def ensure_modules_dir(modules_path: Path) -> None:
    """
    Ensure modules directory exists.
    
    Args:
        modules_path: Path to modules directory
    """
    modules_path.mkdir(parents=True, exist_ok=True)
