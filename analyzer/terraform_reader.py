
from pathlib import Path

# Terraform file extensions we want to inspect
TERRAFORM_EXTENSIONS = {".tf", ".tfvars"}


def read_terraform_files(project_path):
    """
    Read Terraform configuration files from a project.
    Excludes Terraform state, credentials, and hidden directories.
    """

    project = Path(project_path).resolve()
    terraform_files = []

    if not project.is_dir():
        raise ValueError(f"Project directory not found: {project}")

    excluded_dirs = {
        ".terraform",
        ".git",
        ".venv",
        "reports"
    }

    for file_path in project.rglob("*"):

        # Skip excluded directories
        if any(part in excluded_dirs for part in file_path.parts):
            continue

        if file_path.is_file() and file_path.suffix in TERRAFORM_EXTENSIONS:

            content = file_path.read_text(encoding="utf-8")

            terraform_files.append({
                "filename": file_path.name,
                "path": str(file_path.relative_to(project)),
                "content": content
            })

    return terraform_files

