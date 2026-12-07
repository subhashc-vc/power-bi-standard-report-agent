# Power BI Enterprise Report Standardization

A repository that helps people build **consistent, standards-compliant Power BI reports** using GitHub Copilot, a custom Copilot agent, reusable Fabric skills and Python validation scripts.

> New to this? Start with the [Setup Guide](docs/setup-guide.md), then the [User Guide](docs/user-guide.md).

## Contents

1. [What is this?](#what-is-this)
2. [Glossary (plain-English terms)](#glossary-plain-english-terms)
3. [What the agent does](#what-the-agent-does)
4. [Repository layout](#repository-layout)
5. [Quick start](#quick-start)
6. [Documentation map](#documentation-map)
7. [Verified vs assumed](#verified-vs-assumed)
8. [Security principles](#security-principles)
9. [Limitations](#limitations)
10. [Related project](#related-project)

## What is this?

Every team builds Power BI reports a little differently: different colours, fonts, page sizes, number formats and naming. This repository captures one enterprise standard in **written standards**, **machine-readable configuration**, a **Power BI theme**, **layout templates** and **validators**. A Copilot **custom agent** reads those files and helps you:

- turn a **mockup** (an image or PDF of the report you want) into a report definition,
- bind it to a **semantic model** (the data model: tables, relationships, measures) without inventing fields,
- **validate** the result and produce a compliance report,
- keep a documented, reviewable change trail in Git.

## Glossary (plain-English terms)

| Term | Meaning |
|---|---|
| **Power BI report** | The pages and visuals people look at. It reads data from a semantic model. |
| **Semantic model** | The data model behind a report (tables, relationships, measures). Formerly called a "dataset". |
| **PBIP** | *Power BI Project*. A save format where a report and model are stored as a **folder of text files** instead of one binary `.pbix` file. Text files can be reviewed and versioned in Git. |
| **PBIR** | *Power BI Enhanced Report format*. The way a report's pages and visuals are stored as individual JSON files inside a PBIP (`<Name>.Report\definition\`). |
| **TMDL** | *Tabular Model Definition Language*. The text format a PBIP uses for the semantic model (`<Name>.SemanticModel\definition\`). |
| **Git** | A tool that records every change to files so you can review and undo them. |
| **Pull request (PR)** | A request to merge your Git changes into the main branch, where a colleague reviews them first. |
| **GitHub Copilot** | The AI assistant in VS Code (and on GitHub). |
| **Custom agent** | A Copilot persona defined by a file (`.github\agents\*.agent.md`) with its own instructions. Here: *Power BI Enterprise Report Agent*. |
| **Skill** | A reusable set of instructions (and sometimes scripts) that teaches Copilot how to do a task, for example `powerbi-report-cli`. |
| **MCP (Model Context Protocol)** | A standard way for Copilot to talk to outside tools, for example a local semantic model or Fabric. Each tool provider is an "MCP server". |
| **Fabric** | Microsoft Fabric, the platform that hosts Power BI workspaces, Git integration and deployment pipelines. |
| **Design tokens** | Named style values (colours, fonts, spacing) stored in `config\design-tokens.json` so they are defined once. |
| **Theme** | A JSON file Power BI applies to a report to set colours and fonts. |
| **Validator** | A script in `scripts\` that checks files against the standards. |

## What the agent does

The **Power BI Enterprise Report Agent** (defined in [.github/agents/power-bi-report.agent.md](.github/agents/power-bi-report.agent.md)) follows the standards in this repository. Typical work:

1. Reads your mockup and picks a matching layout template.
2. Inspects the semantic model and maps visuals to **real** fields only. It must never invent fields.
3. Creates or edits the PBIP report using the existing Fabric skills and the `powerbi-report-author` CLI.
4. Applies the enterprise theme and design tokens.
5. Runs the validation scripts and summarises results honestly, including anything it could not verify.
6. Asks for explicit approval before any risky action (publishing, overwriting production reports, changing shared models or security roles).

## Repository layout

```text
PowerBI-Standard-Report-Agent\
|-- .github\
|   |-- agents\power-bi-report.agent.md   Custom agent "Power BI Enterprise Report Agent"
|   |-- copilot-instructions.md           Repository-wide Copilot instructions
|   `-- skills\                           Intentionally empty - existing Fabric skills are reused
|-- standards\                            Written standards 01..12 (Markdown)
|-- config\
|   |-- design-tokens.json                Colours, fonts, spacing, validation thresholds
|   |-- visual-standards.json             Rules per visual type
|   |-- data-format-standards.json        Number/date/currency formats
|   `-- approved-exceptions.json          Register of approved exceptions
|-- themes\
|   |-- enterprise-powerbi-theme.json     Power BI theme
|   `-- schema\reportThemeSchema-2.160.json  Local copy of the official theme schema
|-- templates\                            Layout specs (NOT full PBIP projects)
|   |-- executive-dashboard\
|   |-- operational-dashboard\
|   |-- detailed-analysis\
|   `-- visual-component-library\         (each has layout.json + README.md)
|-- mockups\                              Put your PNG/JPG/PDF mockups here
|-- reports\                              Your PBIP report projects
|-- scripts\
|   |-- validate-report.py
|   |-- validate-semantic-model.py
|   `-- generate-compliance-report.py
|-- tests\                                Python unittest tests for the scripts
|-- docs\                                 Guides (see below)
|-- validation-results\                   Generated outputs (not committed)
|-- CHANGELOG.md
`-- README.md
```

## Quick start

Open **Windows PowerShell** and run the following from the repository root (adjust the path if you cloned elsewhere).

```powershell
cd "C:\Users\subhashc\OneDrive - DPR Construction\Documents\Power BI Agent\PowerBI-Standard-Report-Agent"

# 1. Check tools
python --version
node --version
powerbi-report-author doctor

# 2. Confirm the repository's own tests pass
python -m unittest discover -s tests -v

# 3. Open the folder in VS Code (the agent is discovered from .github\agents)
code .
```

Then in VS Code open **Copilot Chat**, open the **agent picker**, choose **Power BI Enterprise Report Agent**, and describe your report. Full steps are in the [Setup Guide](docs/setup-guide.md) and [User Guide](docs/user-guide.md).

To validate an existing PBIP report:

```powershell
python scripts\validate-report.py reports\MyReport\MyReport.pbip `
  --output-json validation-results\report-results.json `
  --output-md validation-results\report-results.md
```

Exit codes: `0` = no FAIL, `1` = at least one FAIL, `2` = usage error.

## Documentation map

| Guide | Read it when you want to... |
|---|---|
| [Setup Guide](docs/setup-guide.md) | Install and check prerequisites, configure Copilot, select the agent |
| [User Guide](docs/user-guide.md) | Provide a mockup and semantic model, create, validate and update a report, add exceptions, troubleshoot |
| [Deployment Guide](docs/deployment-guide.md) | Move a validated report through review, Dev, Test and Prod |
| [Governance Guide](docs/governance-guide.md) | Own and change the standards, approve exceptions, understand scoring and audit trail |
| [Fabric Skills Integration](docs/fabric-skills-integration.md) | See which existing Fabric/user skills and MCP servers the agent reuses |
| [CHANGELOG](CHANGELOG.md) | See what changed between versions |

Standards live in [standards/](standards/) and configuration in [config/](config/).

## Verified vs assumed

This section is deliberate: it separates what was actually run from what you must check yourself.

### Verified in the authoring environment

- The `powerbi-report-author` CLI is installed and its **`doctor` self-check, `scaffold` and `validate` commands worked**.
- The three **validation scripts run** and return the documented exit codes.
- The repository's **unit tests run** (`python -m unittest discover -s tests -v`).
- Prerequisites were present: Python 3.10 (with `jsonschema` and `PyYAML`), Node.js 24, .NET SDK, VS Code with GitHub Copilot, GitHub CLI `gh` (not signed in).
- Skills and MCP servers were visible: Fabric skills (`powerbi-report-cli`, `semantic-model-authoring`, `fabriciq`, others), user skills (`powerbi-modeling`, `power-bi-dax-optimization`, `power-bi-performance-troubleshooting`), and MCP servers `powerbi-modeling-mcp`, `FabricIQ`, `fabric-sqlendpoint`.

### Requires manual verification (not verified here)

| Area | What to do |
|---|---|
| **Power BI Desktop rendering** | Open the generated PBIP in Power BI Desktop and confirm it loads, refreshes and looks right at 1920x1080, 1600x900 and 1366x768. Script validation is structural; it cannot prove visual appearance. |
| **Fabric publishing** | Publishing, Git integration and deployment pipelines were **not executed**. Treat the [Deployment Guide](docs/deployment-guide.md) as options to validate in your own environment. |
| **MCP semantic model access** | Access to your semantic model through `powerbi-modeling-mcp` or `FabricIQ` depends on your permissions and tenant settings. Confirm it works for your model before relying on it. |
| **Copilot on GitHub** | Custom agents must be on the repository's **default branch** to appear there. Not tested. |

Checks the validators cannot confirm are reported as **NOT VERIFIED**, never silently passed.

## Security principles

- **Never store credentials** (passwords, tokens, connection strings with secrets) in this repository. `.gitignore` excludes `.env` files and similar, but you remain responsible.
- **Least privilege**: use accounts with only the access needed.
- **Explicit approval required** before the agent or you publish, overwrite production reports, modify shared semantic models or change security roles.
- **Document changes** through pull requests and the [CHANGELOG](CHANGELOG.md).
- Install additional tools **only with your IT/administrator approval**.

## Limitations

- Templates are **layout specifications**, not complete PBIP projects.
- The agent works from the fields that actually exist in your semantic model; if a mockup shows data that is not in the model, it should flag the gap rather than invent a field.
- `*.pbix` files are not supported in Git here; use PBIP.
- AI output must be reviewed by a person; validators catch rule violations, not business correctness.
- More in the [User Guide](docs/user-guide.md#limitations).

## Related project

[`power-bi-standard-report-agent`](../power-bi-standard-report-agent) is an existing sibling project that organizes and documents TMDL display folders and descriptions. It is separate from this repository and is not modified by it.
