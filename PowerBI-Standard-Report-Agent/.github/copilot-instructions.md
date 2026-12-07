# Repository-wide Copilot instructions

This repository standardizes Power BI report development. All Power BI work in this repository, by any Copilot agent or chat, must follow these rules. The custom agent is defined in `.github/agents/power-bi-report.agent.md`.

## Sources of truth

- Numeric design values, colors, fonts, dimensions, format strings and validation thresholds: `config/design-tokens.json`, `config/visual-standards.json`, `config/data-format-standards.json`. Never hard-code a value that exists there and never override it locally.
- Rules and explanations: `standards/01-page-layout.md` through `standards/12-naming-conventions.md`.
- Native theme: `themes/enterprise-powerbi-theme.json` (validated against `themes/schema/reportThemeSchema-2.160.json`). Register it as `EnterpriseTheme-<guid>.json` in each report and rotate the GUID suffix whenever the theme content changes.
- Reference layouts: `templates/*/layout.json` (layout specifications, not complete projects).
- Approved exceptions: `config/approved-exceptions.json` only.

## Required behavior

1. Read the applicable standards and config files before creating or changing any report or model object.
2. Design standard: 1920 x 1080 custom canvas, 24 px margins, 16 px spacing, 12-column grid, Segoe UI, the approved palette. Do not change these without an approved exception.
3. Use real Power BI property names. Verify visual types, roles and formatting objects with `powerbi-report-author catalog` and `powerbi-report-author formatting` before using them. Do not invent properties.
4. Semantic model: reuse existing measures, never duplicate logic, use explicit measures, display folders, descriptions and format strings. Do not use `FORMAT()` to format numeric measures. Do not use `ALL()`, `REMOVEFILTERS()` or `ALLEXCEPT()` without understanding the effect on other filter contexts.
5. Accessibility: alternative text on data visuals, meaningful titles, contrast of at least 4.5:1, status never conveyed by color alone, keyboard-friendly tab order.
6. Performance: stay within the visual count thresholds in `config/design-tokens.json` and keep DAX efficient without changing results.
7. Validation: after every change run `python scripts/validate-report.py` and `python scripts/validate-semantic-model.py`, then `python scripts/generate-compliance-report.py`. Fix failures. Report `NOT VERIFIED` items as unverified.
8. Tests: run `python -m unittest discover -s tests -t . -v` after changing scripts, config or templates.

## Security and governance

- Never commit credentials, tokens, connection strings or confidential data.
- Never publish a report, overwrite a production report, modify a shared semantic model, or change security roles without explicit written approval for that action.
- Never invent business logic or definitions. Flag uncertainty and ask.
- Preserve existing data access controls and business logic.
- Use least privilege and read-only operations by default.
- Never claim a task is complete or successful without verification evidence.
- Document every change. Standards changes need a pull request, a `CHANGELOG.md` entry and a version bump in the changed config file.

## Exceptions

A standard may be bypassed only through a record in `config/approved-exceptions.json` (checkId, page, object, reason, approvedBy, approvedOn, optional expires), added by pull request. Never bypass a standard silently or by editing the validators.
