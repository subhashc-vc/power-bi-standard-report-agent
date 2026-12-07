# Governance Guide

How the enterprise Power BI standards are **owned, changed, enforced and audited**.

**Terms:** *PR* = pull request (a reviewed request to merge changes in Git). *Exception* = a recorded, approved, time-limited deviation from a standard. *PBIP* = Power BI Project (report/model as text files). Full glossary: [README](../README.md#glossary-plain-english-terms).

## Contents

1. [Ownership](#ownership)
2. [Changing the standards](#changing-the-standards)
3. [Approved exceptions process](#approved-exceptions-process)
4. [Branding override](#branding-override)
5. [Compliance thresholds](#compliance-thresholds)
6. [Review cadence](#review-cadence)
7. [RACI](#raci)
8. [Audit trail](#audit-trail)

## Ownership

| Asset | Where | Suggested owner role |
|---|---|---|
| Written standards | `standards\` | Standards Owner (BI governance lead) |
| Design tokens, visual and data-format rules | `config\*.json` | Standards Owner |
| Theme | `themes\` | Design/Brand steward, with Standards Owner |
| Templates | `templates\` | Standards Owner |
| Validators and tests | `scripts\`, `tests\` | Repository maintainers |
| Agent and Copilot instructions | `.github\` | Repository maintainers |
| Individual reports | `reports\` | Named Report Owner |
| Semantic models | Source model location | Semantic Model Owner (never changed by the agent without approval) |

Role names are suggestions; assign real people in your organisation and record them (for example in a `CODEOWNERS` file if you use one, which is not provided by default).

## Changing the standards

Every change goes through a **pull request**, plus a changelog entry and a version bump.

1. **Propose**: open an issue or PR describing the change and why.
2. **Branch**: `git checkout -b standards/<short-description>`.
3. **Edit** the human-readable file in `standards\` and the matching machine-readable file in `config\` (and `themes\` if relevant) so they stay consistent.
4. **Bump the version** in the changed `config\*.json` file(s) following Semantic Versioning:
   - MAJOR: could make previously compliant reports fail
   - MINOR: new standard/check/template
   - PATCH: wording fixes, no outcome change
5. **Update [CHANGELOG.md](../CHANGELOG.md)** (Keep a Changelog format) under `[Unreleased]`, moving it to a dated version heading at release.
6. **Test**: `python -m unittest discover -s tests -v`, and re-run validators on a sample report to see the effect.
7. **Review**: at least one reviewer from the Standards Owner group approves. Breaking (MAJOR) changes need Standards Owner approval and a communication plan.
8. **Merge** and announce. Allow reports a reasonable adoption window for MAJOR changes.

```powershell
git checkout -b standards/update-example
# ...edit standards\, config\, CHANGELOG.md...
python -m unittest discover -s tests -v
git add .
git commit -m "Update standard: example"
git push -u origin HEAD
```

## Approved exceptions process

A report that cannot meet a standard may get an **approved exception**, recorded in `config\approved-exceptions.json`.

**Record fields**

| Field | Meaning |
|---|---|
| `checkId` | The validator check ID being excepted |
| `page` | Page the exception covers |
| `object` | Visual/object the exception covers |
| `reason` | Business or technical justification |
| `approvedBy` | Approver's name and role |
| `approvedOn` | Date approved (`YYYY-MM-DD`) |
| `expires` | Date the exception ends (`YYYY-MM-DD`) |

**Process**

1. Requester explains the need and tries to comply first.
2. Report Owner supports the request; Standards Owner approves or rejects.
3. Add the record through a **pull request**; the PR is the approval evidence.
4. Keep it **narrow** (one page/object) and **time-limited** - choose an `expires` date, ideally within 6-12 months.
5. Validators are run with `--exceptions config\approved-exceptions.json`. Expired exceptions must not be relied upon; renew (new approval) or fix the report.
6. Review the whole register at each [cadence](#review-cadence) point and remove expired or no-longer-needed entries.

Exceptions never cover security issues such as embedded credentials.

## Branding override

The default look comes from `config\design-tokens.json` and `themes\enterprise-powerbi-theme.json`. If a business unit, client or project legitimately needs different branding:

1. Request approval from the Standards Owner and Design/Brand steward.
2. Prefer a **separate, named theme file** and a documented override instead of editing the enterprise theme.
3. Record the override (scope, owner, date, expiry or review date) via an approved exception and/or a PR note.
4. Validate with the theme schema copy in `themes\schema\` and re-run the validators; remaining non-compliance must be covered by exceptions.
5. Accessibility and data-format standards still apply unless explicitly excepted.

## Compliance thresholds

Defined in `config\design-tokens.json` under `validation`:

| Setting | Value | Meaning |
|---|---|---|
| `passThresholdPercent` | **90** | Minimum compliance score for a pass |
| `minimumCoveragePercent` | **70** | Minimum share of checks that could actually be verified |

How scoring works:

- Statuses: PASS, FAIL, WARNING, NOT VERIFIED, NOT APPLICABLE.
- The **score** uses only verified, applicable checks.
- **Coverage** is reported separately. A high score with coverage below 70% is **not** a sufficient result; verify the remaining items manually.
- Severities: critical, major, minor, info. Treat any unexcepted **critical** FAIL as blocking regardless of score.
- Any change to these thresholds is a standards change (PR + CHANGELOG + version bump).

## Review cadence

| Activity | Frequency (suggested) | Who |
|---|---|---|
| Standards review (relevance, feedback, tooling updates) | Quarterly | Standards Owner |
| Exceptions register review (expired/obsolete entries) | Quarterly, and before each release | Standards Owner |
| Theme/brand check | Annually or on rebrand | Design/Brand steward |
| Validator/test health and dependency check (Python, Power BI schema versions) | Each Power BI Desktop major update, or at least semi-annually | Maintainers |
| Report compliance spot-check | Per release and periodically for key reports | Report Owner |

Cadences are suggestions; adjust to your organisation.

## RACI

R = Responsible, A = Accountable, C = Consulted, I = Informed.

| Activity | Standards Owner | Report Owner | Semantic Model Owner | Maintainers | Report Builder / Agent user | Reviewer |
|---|---|---|---|---|---|---|
| Define/change standards | A | C | C | R | I | R |
| Maintain validators and tests | C | I | I | A/R | I | C |
| Build a report | I | A | C | I | R | C |
| Run validation, fix FAILs | I | A | I | I | R | C |
| Approve an exception | A | R (requests) | C | I | I | C |
| Change a shared semantic model | I | C | A/R | I | C | C |
| Change security roles | I | C | A/R | I | I | C |
| Publish to Test | I | A | I | I | R | C |
| Publish to Prod | I | A | C | I | R | R |
| Roll back a release | I | A | C | C | R | C |

## Audit trail

Evidence that standards were followed should be reconstructable from the repository:

- **Git history** shows who changed what and when. Use descriptive commit messages.
- **Pull requests** record review and approval, including links to the compliance report summary and manual check results.
- **CHANGELOG.md** records standards changes by version and date.
- **config\approved-exceptions.json** records who approved each exception, when, why and until when.
- **Compliance reports** (`validation-results\compliance-report.md` / `.json`) are generated and **not committed** by default. Attach them to PRs, or archive them in an approved location, if your policy requires retention.
- Never put secrets in commits or PR text. If a secret is committed by mistake, treat it as compromised and rotate it with your security team.
