# User Guide

How to use the **Power BI Enterprise Report Agent** to build, validate and update standards-compliant reports. If you have not set up yet, do [Setup Guide](setup-guide.md) first.

**Quick terms:** *PBIP* = Power BI Project (a folder of text files). *PBIR* = the text format for report pages and visuals. *TMDL* = the text format for the semantic model. *MCP* = how Copilot connects to outside tools. *Skill* = reusable Copilot instructions. *Custom agent* = a Copilot persona defined by a file. Full glossary: [README](../README.md#glossary-plain-english-terms).

## Contents

1. [The workflow at a glance](#1-the-workflow-at-a-glance)
2. [Select the agent](#2-select-the-agent)
3. [Provide a mockup](#3-provide-a-mockup)
4. [Provide or connect a semantic model](#4-provide-or-connect-a-semantic-model)
5. [Create a report](#5-create-a-report)
6. [Validate](#6-validate)
7. [Understand the results](#7-understand-the-results)
8. [Update the standards](#8-update-the-standards)
9. [Add an exception](#9-add-an-exception)
10. [Troubleshooting and FAQ](#troubleshooting-and-faq)
11. [Limitations](#limitations)

## 1. The workflow at a glance

```text
Mockup + semantic model  ->  Agent builds PBIP report  ->  Validate (scripts)
        ->  Open in Power BI Desktop and check manually  ->  Pull request  ->  (approved) publish
```

Publishing is covered in the [Deployment Guide](deployment-guide.md).

## 2. Select the agent

1. Open the repository root as the workspace in VS Code: `code .`
2. Open Copilot Chat (`Ctrl+Alt+I`).
3. Open the **agent picker** and choose **Power BI Enterprise Report Agent**.

## 3. Provide a mockup

A mockup is an image or PDF showing what the report should look like (a sketch, a PowerPoint export, a screenshot of an old report).

1. Save the file(s) into `mockups\`. Use the naming pattern `<ReportName>-page<N>.png`, for example:
   - `mockups\SalesOverview-page1.png`
   - `mockups\SalesOverview-page2.png`
   - PNG, JPG and PDF are accepted.
2. Do not include confidential data in mockups that will be committed to a shared repository. Check with your data owner first.
3. Tell the agent about them:

```text
Use the mockups in mockups\SalesOverview-page1.png and SalesOverview-page2.png.
Pick the best matching template from templates\, list the visuals you identified on each
page, and ask me about anything unclear before creating files.
```

The four templates are layout **specifications** (not complete projects): `executive-dashboard`, `operational-dashboard`, `detailed-analysis`, `visual-component-library`. Each has a `layout.json` and a `README.md`.

## 4. Provide or connect a semantic model

The agent must **never invent fields**. Every visual must bind to a table/column/measure that really exists. Choose one option:

**Option A - Local PBIP semantic model (recommended for beginners).** Place or reference a PBIP `<Name>.SemanticModel` folder (TMDL text files) on disk, typically beside the report in `reports\`. Tell the agent the path:

```text
The semantic model is at reports\SalesOverview\SalesOverview.SemanticModel.
Read its tables, columns and measures and use only those.
```

**Option B - A model in a Fabric / Power BI workspace.** The agent may query it through authorised tools (for example the `FabricIQ` or `powerbi-modeling-mcp` MCP servers and the `semantic-model-authoring` skill). You need permission on that workspace and model. Give the workspace and model *name*, never a password or token. Access through MCP was **not verified** for your tenant; if it does not work, export or pull the model to a local PBIP (Option A).

**Safety:** reading a model is fine. Do **not** let anyone modify a *shared* semantic model or change security roles without explicit approval from its owner.

If the mockup needs a measure that does not exist, ask the agent to **list the gaps** and have the model owner add the measure (the `powerbi-modeling` and `power-bi-dax-optimization` skills can help draft DAX, which a human must review).

## 5. Create a report

Example prompt:

```text
Create a Power BI report called SalesOverview in reports\SalesOverview, bound to the
local semantic model above, following the mockups and the executive-dashboard template.
Apply the enterprise theme. List every field you used. Do not publish anything.
Then run the validators and summarise the results, including NOT VERIFIED items.
```

The agent will typically scaffold a PBIP project (using the `powerbi-report-author` CLI and the `powerbi-report-cli` skill), apply `themes\enterprise-powerbi-theme.json`, add pages and visuals, and report what it did.

**Always do these manual checks yourself:**

1. Open the `.pbip` file in **Power BI Desktop** and confirm it opens with no errors.
2. Refresh the data and check representative visuals show sensible values.
3. Check the page at **1920x1080, 1600x900 and 1366x768**.
4. Check against your mockup.

Power BI Desktop rendering was **not verified** by the authors of this repository; script checks are structural.

## 6. Validate

Run these from the repository root.

**Report validation** (accepts a `.pbip` file, a `.Report` folder, or a folder containing `definition\`):

```powershell
python scripts\validate-report.py reports\SalesOverview\SalesOverview.pbip `
  --output-json validation-results\report-results.json `
  --output-md validation-results\report-results.md
```

Useful options:

| Option | Purpose |
|---|---|
| `--config-dir config` | Folder with the standards JSON files (default shown) |
| `--exceptions config\approved-exceptions.json` | Exceptions register to honour |
| `--skip-cli` | Skip the `powerbi-report-author` CLI check (useful if the CLI is not installed) |

**Semantic model validation** (a `.SemanticModel` folder or its `definition\` folder):

```powershell
python scripts\validate-semantic-model.py reports\SalesOverview\SalesOverview.SemanticModel `
  --output-json validation-results\model-results.json `
  --output-md validation-results\model-results.md
```

**Combined compliance report:**

```powershell
python scripts\generate-compliance-report.py `
  --inputs validation-results\report-results.json validation-results\model-results.json `
  --out-dir validation-results `
  --name SalesOverview
```

This writes `validation-results\compliance-report.md` and `compliance-report.json`. Files in `validation-results\` are generated and are **not committed** (only `.gitkeep` is).

**Exit codes** for the two validators: `0` = no FAIL, `1` = at least one FAIL, `2` = usage error (for example, a wrong path).

You can also ask the agent: *"Run the validators on reports\SalesOverview and summarise."*

## 7. Understand the results

| Status | Meaning |
|---|---|
| **PASS** | Check ran and the report complies |
| **FAIL** | Check ran and found a violation - fix it (or request an exception) |
| **WARNING** | Something worth reviewing, not a hard violation |
| **NOT VERIFIED** | The script could not determine the answer (for example it needs visual inspection) - a human must check |
| **NOT APPLICABLE** | The check does not apply to this report |

Severities: `critical`, `major`, `minor`, `info`.

The **compliance score** counts only checks that were verified *and* applicable. **Coverage** (how much could be verified) is reported **separately**, so a high score with low coverage is not a clean bill of health. Thresholds (from `config\design-tokens.json`): pass at **90%** score and at least **70%** coverage. See the [Governance Guide](governance-guide.md#compliance-thresholds).

## 8. Update the standards

Standards are changed through Git, not edited ad hoc.

1. Create a branch: `git checkout -b standards/short-description`
2. Edit the human-readable standard in `standards\` **and** the matching machine-readable file in `config\` (`design-tokens.json`, `visual-standards.json`, `data-format-standards.json`) so they agree. The theme in `themes\` may also need updating.
3. Bump the `version` in the changed config file(s).
4. Add an entry to [CHANGELOG.md](../CHANGELOG.md) under `[Unreleased]` (and a new version heading at release time).
5. Run the tests and validators:

```powershell
python -m unittest discover -s tests -v
```

6. Commit, push and open a **pull request** for review:

```powershell
git add .
git commit -m "Update standard: <short description>"
git push -u origin HEAD
```

Full process and approvals: [Governance Guide](governance-guide.md#changing-the-standards).

## 9. Add an exception

If a report must deviate from a standard for a good reason, record an **approved exception** rather than ignoring the failure. Edit `config\approved-exceptions.json` through a pull request. Each record has these fields:

| Field | Meaning |
|---|---|
| `checkId` | The ID of the check being excepted (from the validator output) |
| `page` | The page it applies to |
| `object` | The visual or object it applies to |
| `reason` | Why the exception is needed |
| `approvedBy` | Name of the approver |
| `approvedOn` | Approval date (`YYYY-MM-DD`) |
| `expires` | Date the exception stops applying (`YYYY-MM-DD`) |

Look at the existing structure of the file and copy it; the example below is illustrative only (the check ID and names are made up):

```json
{
  "checkId": "EXAMPLE-CHECK-ID",
  "page": "Executive Summary",
  "object": "Revenue by Region",
  "reason": "Regulatory table requires a non-standard column order.",
  "approvedBy": "Jane Doe (Report Owner)",
  "approvedOn": "2026-12-07",
  "expires": "2027-06-30"
}
```

Then re-run validation with `--exceptions config\approved-exceptions.json`. Exceptions should be narrow (one page/object), time-limited and approved by the right role. See [Governance Guide](governance-guide.md#approved-exceptions-process).

## Troubleshooting and FAQ

**The agent does not appear in the picker.**
Make sure you opened the *repository root* (the folder containing `.github`) via **File > Open Folder**, not a parent or sub folder. Confirm `.github\agents\power-bi-report.agent.md` exists. Reload VS Code (`Ctrl+Shift+P` > *Developer: Reload Window*). Ensure Copilot is signed in and up to date. On GitHub.com the file must be on the default branch.

**`python` is not recognised.**
Python is not installed or not on PATH. Try `py --version`. Install only with IT approval.

**`ModuleNotFoundError: jsonschema` or `yaml`.**
Ask IT for approval, then `python -m pip install jsonschema PyYAML`.

**`powerbi-report-author` is not recognised.**
It is an npm global tool. Check `npm ls -g --depth=0`. Install only with IT approval. Meanwhile, run validators with `--skip-cli`, which skips the CLI-based check (that check will then be NOT VERIFIED).

**Validator exits with code 2.**
Usage error - usually a wrong path or missing argument. Check the path points to a `.pbip`, a `.Report` folder or a folder containing `definition\`. Quote paths with spaces.

**Validator exits with code 1.**
At least one check FAILED. Open the Markdown output, fix the items (or raise an exception request) and re-run.

**Many checks say NOT VERIFIED.**
Expected for things only visible when rendered. Verify manually in Power BI Desktop and note the result in your pull request.

**The agent wants to use a field that does not exist.**
Stop and correct it. Ask: *"Show where this field exists in the semantic model."* Fields must never be invented.

**The agent cannot reach my semantic model through MCP.**
Check you have access to the workspace/model, that you are signed in, and that your admin permits the MCP server. Fall back to a local PBIP SemanticModel folder.

**Power BI Desktop will not open the project.**
Ensure the PBIR/preview features required for PBIP are enabled in Power BI Desktop options (your version may differ) and that the project's folder structure was not damaged. Re-run `powerbi-report-author validate`, and see `powerbi-report-author --help` for options.

**Git or file-lock errors in OneDrive.**
Pause OneDrive sync, or use a non-synced folder.

**Do I commit `.pbix` files?**
No. They are ignored. Use PBIP so changes can be reviewed.

**Where do my validation outputs go?**
`validation-results\`. They are not committed.

**Can the agent publish for me?**
Only with your explicit approval, and only following the [Deployment Guide](deployment-guide.md).

## Limitations

- Templates are layout specs, not finished PBIP projects.
- Validators check structure and configured rules; they cannot judge business correctness or visual appeal.
- Power BI Desktop rendering, Fabric publishing and MCP model access were not verified by the repository authors; confirm them in your environment ([README](../README.md#verified-vs-assumed)).
- AI-generated output can be wrong. A human must review every change before it merges or is published.
- The agent cannot create data that does not exist in the semantic model.
- The standards are version 1.0.0; later changes are tracked in the [CHANGELOG](../CHANGELOG.md).
