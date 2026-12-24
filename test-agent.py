
import json
from pathlib import Path
from datetime import datetime, timezone

from analyzer.foundry_client import connect_to_foundry
from analyzer.agent_review import review_terraform_report

REPORT_PATH = Path("reports/latest_report.json")
OUTPUT_PATH = Path("reports/ai_review.json")

with REPORT_PATH.open("r", encoding="utf-8") as file:
    report = json.load(file)

project, client, credential, agent_name = connect_to_foundry()

try:
    print("\nSending Terraform report to Foundry...\n")

    review = review_terraform_report(client, report)

    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "agent_name": agent_name,
        "source_report": str(REPORT_PATH),
        "review": review
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=4)

    print("\n=== FOUNDRY TERRAFORM REVIEW ===\n")
    print(review)

    print("\nAI review saved successfully:")
    print(OUTPUT_PATH.resolve())

finally:
    client.close()
    project.close()
    credential.close()

