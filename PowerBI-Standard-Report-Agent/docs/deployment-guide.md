# Deployment Guide

How a validated report moves from your laptop to production using a **PBIP/Git-based flow**.

> **Honesty note:** the options below are presented for you to **validate in your own environment**. Publishing to Fabric, Git integration and deployment pipelines were **not executed** while authoring this repository. Follow your organisation's change-management rules and get explicit approval before touching shared or production content.

**Terms:** *PBIP* = Power BI Project (report/model as text files). *Git integration* = a Fabric feature that syncs a workspace with a Git repository. *Deployment pipeline* = a Fabric feature that promotes content between Dev, Test and Prod workspaces. *PR* = pull request.

## Contents

1. [The flow](#1-the-flow)
2. [Pre-deployment checklist](#2-pre-deployment-checklist)
3. [Review the diff and open a pull request](#3-review-the-diff-and-open-a-pull-request)
4. [Publish options (with explicit approval)](#4-publish-options-with-explicit-approval)
5. [Promote Dev to Test to Prod](#5-promote-dev-to-test-to-prod)
6. [Manual post-deployment checks](#6-manual-post-deployment-checks)
7. [Rollback via Git](#7-rollback-via-git)
8. [Rules that always apply](#8-rules-that-always-apply)

## 1. The flow

```text
Author locally (PBIP)
   -> Validate (scripts)
   -> Review the Git diff
   -> Pull request + review
   -> [explicit approval] Publish to Dev
   -> Test (manual checks) -> Prod
   -> If needed: roll back via Git
```

## 2. Pre-deployment checklist

Run from the repository root:

```powershell
python -m unittest discover -s tests -v

python scripts\validate-report.py reports\MyReport\MyReport.pbip `
  --output-json validation-results\report-results.json `
  --output-md validation-results\report-results.md

python scripts\validate-semantic-model.py reports\MyReport\MyReport.SemanticModel `
  --output-json validation-results\model-results.json `
  --output-md validation-results\model-results.md

python scripts\generate-compliance-report.py `
  --inputs validation-results\report-results.json validation-results\model-results.json `
  --out-dir validation-results --name MyReport
```

Confirm:

- [ ] No **FAIL** results (exit code `0`), or each FAIL has an approved, unexpired [exception](governance-guide.md#approved-exceptions-process)
- [ ] Compliance score is at least **90%** and coverage at least **70%** (see [thresholds](governance-guide.md#compliance-thresholds))
- [ ] Every **NOT VERIFIED** item has been checked manually and noted
- [ ] The report opens in Power BI Desktop, refreshes, and looks correct at **1920x1080, 1600x900 and 1366x768**
- [ ] No secrets, `.pbix` files or `.pbi\localSettings.json` / `cache.abf` files are in the change (check `git status`)
- [ ] `CHANGELOG.md` updated if standards changed

## 3. Review the diff and open a pull request

```powershell
git status
git checkout -b report/myreport-initial
git add reports\MyReport
git diff --staged --stat
git diff --staged
git commit -m "Add MyReport PBIP report"
git push -u origin HEAD
```

Open a PR (on GitHub or with `gh pr create`; `gh` needs `gh auth login` first). In the description include the compliance report summary, manual-check results, the semantic model used and any exceptions. A second person reviews before merge.

Reading a PBIP diff: changes appear as small text edits to JSON (report pages/visuals) and TMDL (model) files. Look for unexpected changes to data sources, security roles (`roles`), or other reports.

## 4. Publish options (with explicit approval)

Get written approval from the report owner (and the semantic model owner if a model is affected) **before** any option below. Pick the one your organisation supports and validate it first in a **non-production** workspace.

### Option A - Fabric Git integration

Connect a Fabric/Power BI workspace to the Git repository folder and branch, then sync (update the workspace from Git). Typical idea: the workspace for Dev tracks a branch; merging a PR changes what the workspace can pull. Settings and permissions are tenant-specific; see the Fabric documentation and the `git-integration-operations-cli` skill if available to you.

### Option B - Deployment pipelines

Use a Fabric deployment pipeline with Dev, Test and Prod stages. Assign workspaces to stages and deploy forward stage by stage. Configure deployment rules (for example data-source or parameter differences per stage) as needed. See the `deployment-pipelines-authoring-cli` skill if available.

### Option C - `powerbi-report-author` management mode

The `powerbi-report-author` CLI offers management commands for publishing. Check what is available with:

```powershell
powerbi-report-author --help
powerbi-report-author doctor
```

Use it only against the intended workspace, and never to overwrite an existing production report unless that was explicitly approved. Command details were not exercised for publishing here; read the CLI help and the `powerbi-report-cli` skill first.

## 5. Promote Dev to Test to Prod

| Stage | Purpose | Gate to move on |
|---|---|---|
| **Dev** | Builders try changes | PR approved, validators clean |
| **Test** | Business/QA review with realistic data | Manual checks done, owner sign-off |
| **Prod** | Audience uses the report | Explicit approval; change recorded (PR link, version) |

Never edit Prod directly. Make changes in Git, validate, and promote.

## 6. Manual post-deployment checks

In the target workspace:

- [ ] Report opens and every page loads without visual errors
- [ ] Semantic model is bound to the **correct** model for that stage
- [ ] Data refresh succeeds and numbers match a trusted source for a few representative visuals
- [ ] Filters, slicers, drill-through and bookmarks work
- [ ] Row-level security behaves as expected for a test user (do not change roles without approval)
- [ ] Layout checked at 1920x1080, 1600x900 and 1366x768
- [ ] Access list matches the intended audience (least privilege)

## 7. Rollback via Git

Because everything is in Git, you can return to a previous version.

```powershell
# Find the last good commit
git log --oneline -- reports\MyReport

# Safest: create a new commit that undoes a bad commit
git revert <bad-commit-id>
git push

# Or inspect an older version of the files without changing history
git show <good-commit-id>:reports/MyReport/MyReport.Report/definition/report.json
```

Then redeploy the reverted version through the same approved path (Git sync, pipeline or CLI) and repeat the manual checks. Avoid rewriting shared history (`git reset --hard` plus force-push) unless your Git administrator instructs you to.

Record the rollback in the PR/issue so the [audit trail](governance-guide.md#audit-trail) is complete. Note that Git restores **files**; it does not restore data already refreshed in the service.

## 8. Rules that always apply

- **Never publish, overwrite production reports, modify shared semantic models or change security roles without explicit approval.**
- Never store credentials in the repository.
- Use least-privilege accounts and workspace roles.
- Document each change (PR description, CHANGELOG for standards changes).
