import subprocess
from pathlib import Path


def run_terraform_command(command, project_path, timeout=120):
    """Run a Terraform command and capture its output."""

    try:
        result = subprocess.run(
            command,
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=timeout
        )

        return {
            "command": " ".join(command),
            "success": result.returncode == 0,
            "returncode": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip()
        }

    except subprocess.TimeoutExpired:
        return {
            "command": " ".join(command),
            "success": False,
            "returncode": None,
            "stdout": "",
            "stderr": f"Command timed out after {timeout} seconds."
        }

    except FileNotFoundError:
        return {
            "command": " ".join(command),
            "success": False,
            "returncode": None,
            "stdout": "",
            "stderr": "Terraform executable not found. Check your installation."
        }


def validate_terraform_project(project_path):
    """Run formatting, initialization, and validation checks."""

    project = Path(project_path).resolve()

    if not project.is_dir():
        raise ValueError(f"Project directory not found: {project}")

    results = []

    # Check formatting
    fmt_result = run_terraform_command(
        ["terraform", "fmt", "-check", "-recursive"],
        project
    )
    results.append(fmt_result)

    # Initialize without connecting to a remote backend
    init_result = run_terraform_command(
        ["terraform", "init", "-backend=false", "-input=false"],
        project
    )
    results.append(init_result)

    # Only validate if initialization succeeds
    if init_result["success"]:
        validate_result = run_terraform_command(
            ["terraform", "validate", "-no-color"],
            project
        )
        results.append(validate_result)
    else:
        results.append({
            "command": "terraform validate",
            "success": False,
            "returncode": None,
            "stdout": "",
            "stderr": "Skipped because Terraform initialization failed."
        })

    return results
