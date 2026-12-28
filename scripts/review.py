
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))       

from analyzer.terraform_reader import read_terraform_files
from analyzer.validator import validate_terraform_project
from analyzer.foundry_client import connect_to_foundry
from analyzer.agent_review import review_terraform_report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tf-dir", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    tf_dir = Path(args.tf_dir).resolve()

    print(f"Reviewing Terraform directory: {tf_dir}")

    # Read Terraform files, excluding variable files from AI submission.
    files = read_terraform_files(tf_dir)
    safe_files = [
        file for file in files
        if Path(file["filename"]).suffix == ".tf"
    ]

    if not safe_files:
        raise SystemExit("No Terraform .tf files found.")

    print(f"Terraform files discovered: {len(safe_files)}")

    # Run local Terraform validation.
    validation_results = validate_terraform_project(tf_dir)

    for result in validation_results:
        status = "PASS" if result["success"] else "FAIL"
        print(f"{status}: {result['command']}")

    report = {
        "project": tf_dir.name,
        "terraform_files": safe_files,
        "validation_results": validation_results
    }

    # Connect to the existing Microsoft Foundry agent.
    project, client, credential, agent_name = connect_to_foundry()

    try:
        print(f"Sending report to Foundry agent: {agent_name}")

        findings_report = review_terraform_report(client, report)

        output = {
            "metadata": {
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "target_directory": str(tf_dir),
                "agent_name": agent_name,
                "engine": "microsoft-foundry"
            },
            "summary": {
                "total_findings": len(findings_report["findings"])
            },
            "findings": findings_report["findings"]
        }

        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(output, indent=2),
            encoding="utf-8"
        )

        print(f"Saved {len(output['findings'])} finding(s) to {output_path}")

    finally:
        client.close()
        project.close()
        credential.close()


if __name__ == "__main__":
    main()

