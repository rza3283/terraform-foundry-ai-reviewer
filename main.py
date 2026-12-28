import json
from pathlib import Path

from analyzer.terraform_reader import read_terraform_files
from analyzer.validator import validate_terraform_project


# Locate the Terraform project (parent directory)
PROJECT_PATH = Path(__file__).resolve().parent / "infra"

# Store generated reports in this application folder
REPORT_PATH = Path(__file__).resolve().parent / "reports" / "latest_report.json"


def main():
    print("\n=== Terraform Cloud Engineer Agent ===\n")

    # 1. Read Terraform configuration files
    files = read_terraform_files(PROJECT_PATH)

    # Only include .tf files in the report.
    # Do not send .tfvars files, which may contain secrets.
    safe_files = [
        file for file in files
        if Path(file["filename"]).suffix == ".tf"
    ]

    print(f"Terraform files discovered: {len(safe_files)}")

    # 2. Run Terraform validation
    print("\nRunning Terraform checks...")

    validation_results = validate_terraform_project(PROJECT_PATH)

    for result in validation_results:
        status = "PASS" if result["success"] else "FAIL"
        print(f"{status}: {result['command']}")

    # 3. Build consolidated report
    report = {
        "project": PROJECT_PATH.name,
        "terraform_files": safe_files,
        "validation_results": validation_results
    }

    # 4. Save report locally
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with REPORT_PATH.open("w", encoding="utf-8") as report_file:
        json.dump(report, report_file, indent=4)

    print("\nReport generated successfully.")
    print(f"Location: {REPORT_PATH}")


if __name__ == "__main__":
    main()

