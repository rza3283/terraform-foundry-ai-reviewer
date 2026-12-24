# Terraform AI Review Pipeline

An automated Infrastructure-as-Code (IaC) review pipeline that validates Terraform configurations, analyzes infrastructure context with **Microsoft Foundry**, authenticates via **Azure Identity**, and persists structured, audit-ready **JSON** reports on every pull request.

## Why I Built This
Static IaC validation (`terraform validate`) catches syntax and schema errors, but it misses architectural, security, and operational risks. This pipeline adds an automated AI review layer on top of standard Terraform checks so engineering teams get contextual, repeatable findings and structured audit artifacts before changes reach production.

## Architecture Overview

1. **Trigger & Validation (GitHub Actions / Terraform)**
   On pull requests touching `.tf`, `.tfvars`, or pipeline scripts, the workflow runs `terraform fmt -check`, `terraform init -backend=false`, and `terraform validate` to catch syntax and configuration issues first.
2. **Authentication (Azure Identity / OIDC)**
   The workflow exchanges a short-lived GitHub OIDC token for an Azure session via `azure/login`. The Python orchestrator uses `DefaultAzureCredential` to authenticate against the Microsoft Foundry project with least-privilege RBAC—no long-lived client secrets stored in GitHub.
3. **Orchestration & Analysis (Python + Microsoft Foundry)**
   A Python script (`scripts/review.py`) reads the Terraform configuration context, submits it to the configured Microsoft Foundry model endpoint, and parses the findings into a structured format with severity levels, affected resource addresses, rationale, and remediation guidance.
4. **Persistence & PR Feedback (JSON Artifacts + GitHub PR Comments)**
   Findings are written to a persistent JSON audit report (`reports/ai-audit.json`), uploaded as a workflow artifact (30-day retention), and summarized in a single auto-updating pull request comment.

## Tech Stack
- **IaC:** Terraform (`fmt`, `init`, `validate`)
- **Orchestration:** Python 3.12
- **AI Analysis:** Microsoft Foundry
- **Auth & Security:** Azure Identity (`DefaultAzureCredential`), GitHub OIDC federation
- **CI/CD:** GitHub Actions
- **Output:** Structured JSON audit reports

## Repository Structure

```text
terraform-foundry-ai-reviewer/
├── .gitignore
├── README.md
├── requirements.txt
├── main.py
├── test-agent.py
├── test_foundry.py
├── analyzer/
│   ├── __init__.py
│   ├── agent_review.py
│   ├── foundry_client.py
│   ├── report.py
│   ├── terraform_reader.py
│   └── validator.py
└── reports/
    ├── ai_review.json
    └── latest_report.json
