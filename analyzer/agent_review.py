import json


def review_terraform_report(openai_client, report):

    report_json = json.dumps(report, indent=2)

    prompt = f"""
You are an Azure Cloud Engineer specializing in Terraform.

Review this Terraform project.

Analyze:

1. Azure networking and subnet configuration.
2. Network security group rules.
3. Security exposures.
4. Azure infrastructure best practices.
5. Configuration problems.
6. Potential deployment risks.

For every finding include:

- Finding
- Severity: Critical, High, Medium, or Low
- Explanation
- Evidence from the Terraform configuration
- Recommended fix
- Validation steps

Distinguish confirmed errors from recommendations.

Never claim infrastructure was deployed.
Never execute terraform apply.

TERRAFORM PROJECT:

{report_json}
"""

    conversation = openai_client.conversations.create()

    response = openai_client.responses.create(
        conversation=conversation.id,
        input=prompt
    )

    return response.output_text
