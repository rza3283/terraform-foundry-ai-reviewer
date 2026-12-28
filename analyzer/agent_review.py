
import json
import re


def review_terraform_report(openai_client, report):
    report_json = json.dumps(report, indent=2)

    prompt = f"""
You are a senior Azure Cloud Engineer and Terraform security reviewer.

Analyze this Terraform report for security, networking, reliability,
governance, encryption, IAM, and deployment risks.

Return ONLY valid JSON in this format:

{{
  "findings": [
    {{
      "id": "TF-AI-001",
      "severity": "critical",
      "category": "Network Exposure",
      "resource_address": "azurerm_network_security_group.example",
      "summary": "Short description.",
      "rationale": "Why this matters.",
      "remediation": "Specific Terraform change."
    }}
  ]
}}

Severity must be critical, high, medium, low, or info.
Use actual Terraform resource addresses when identifiable.
Do not invent resources or claim infrastructure was deployed.
If no issues exist, return {{"findings": []}}.
Do not include Markdown fences or prose outside JSON.

TERRAFORM REPORT:
{report_json}
"""

    conversation = openai_client.conversations.create()

    response = openai_client.responses.create(
        conversation=conversation.id,
        input=prompt
    )

    raw_text = response.output_text.strip()

    # Remove optional Markdown fences.
    if raw_text.startswith("```"):
        raw_text = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            raw_text,
            flags=re.IGNORECASE
        ).strip()

    parsed = json.loads(raw_text)

    if not isinstance(parsed, dict):
        raise ValueError("Foundry returned an invalid JSON object.")

    raw_findings = parsed.get("findings", [])

    if not isinstance(raw_findings, list):
        raise ValueError("Foundry findings must be a list.")

    # Normalize both old and new agent response formats.
    normalized = []

    valid_severities = {"critical", "high", "medium", "low", "info"}

    for index, finding in enumerate(raw_findings, start=1):
        if not isinstance(finding, dict):
            continue

        severity = str(finding.get("severity", "info")).lower()
        if severity not in valid_severities:
            severity = "info"

        normalized.append({
            "id": finding.get("id", f"TF-AI-{index:03d}"),
            "severity": severity,
            "category": finding.get("category", "General"),
            "resource_address": finding.get(
                "resource_address",
                finding.get("resource", "general")
            ),
            "summary": finding.get(
                "summary",
                finding.get("finding", finding.get("title", "Unspecified finding"))
            ),
            "rationale": finding.get(
                "rationale",
                finding.get("explanation", "")
            ),
            "remediation": finding.get(
                "remediation",
                finding.get("recommended_fix", "")
            )
        })

    return {"findings": normalized}
