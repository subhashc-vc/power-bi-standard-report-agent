# 12 - Naming Conventions

## Purpose

One naming scheme for reports, pages, visuals, bookmarks, semantic model objects, themes, repository files and Git, so objects can be found, reviewed and validated consistently.

## Config source

| Topic | JSON path |
|---|---|
| Measure names | `config/data-format-standards.json` -> `semanticModel.naming.measureNameRegex`, `measureNameRegexNote`, `forbiddenMeasurePrefixes`, `forbiddenNameCharacters`, `forbiddenNameSubstrings`, `tier` |
| Display folder names | `semanticModel.displayFolders.regex`, `separator`, `preferredTemplate` |
| Percentage measure name hints | `percentageMeasureNamePatterns` |
| Identifier / key name patterns | `semanticModel.dataTypes.identifierNamePatterns`, `semanticModel.summarization.keyAndIdNamePatterns`, `semanticModel.hiddenTechnicalColumns.namePatterns` |
| Theme source file and palette override | `config/design-tokens.json` -> `tokenSet.paletteOverride` |
| Tier names | `design-tokens.json` -> `enforcementTiers` |

## Enforcement legend

| Tier label | `enforcementTiers` key | Validator outcome |
|---|---|---|
| **Mandatory** | `mandatory` | FAIL |
| **Recommended default** | `recommended` | WARNING unless an approved exception exists |
| **Allowed exception** | `allowedException` | Acceptable when listed in `config/approved-exceptions.json` |
| **Unsupported native property** | `unsupportedNative` | Design target; cannot be enforced through a native property |
| **Requires manual verification** | `manualVerification` | NOT VERIFIED until a person confirms |
| **Guidance (not machine-enforced)** | n/a | Advice not present in config; reviewed by people only |

Only measure names and display folders are checked by config-driven rules (SM-001, SM-005). Everything else on this page is Guidance (not machine-enforced) unless stated.

---

## 1. Semantic model objects

### 1.1 Measures (SM-001) - Mandatory

| Rule | Config |
|---|---|
| Must match `^[A-Z0-9][^\[\]]{0,79}$`: first character a capital letter or digit; no `[` or `]`; at most 80 characters in total. | `naming.measureNameRegex` |
| Must not start with `m_`, `msr_`, `Measure `, `calc_` or `tmp_`. | `naming.forbiddenMeasurePrefixes` |
| Must not contain `[`, `]` or two consecutive spaces. | `forbiddenNameCharacters`, `forbiddenNameSubstrings` |
| Business-friendly words with spaces. | `measureNameRegexNote` |

Examples:

| Good | Bad | Reason |
|---|---|---|
| `Total Actual Cost` | `m_ActualCost` | Forbidden prefix and not business-friendly |
| `Budget Consumed %` | `Measure Budget` | Forbidden prefix `Measure ` |
| `Percent Complete` | `% Complete` | First character must be a capital letter or digit (see below) |
| `Open Items Count` | `Open  Items` | Double space |

Name patterns for percentage measures (`percentageMeasureNamePatterns`) are `%`, `(?i)\bpct\b`, `(?i)percent`, `(?i)\bmargin\b`, `(?i)\brate\b`. Measures whose names match are expected to use the percentage format ([06](06-semantic-model.md) section 3.5).

Practical guidance (Guidance, not machine-enforced): lead with the noun, then the qualifier (`Cost Variance`, `Cost Variance %`); keep the same suffix convention across the model (`YTD`, `PY`, `%`); use the same words as the business glossary.

### 1.2 Columns

| Rule | Tier |
|---|---|
| Business-friendly words with spaces, title case: `Project Name`, `Cost Code`. | Guidance (not machine-enforced) |
| Keys end in `Key` or `ID` (for example `Project Key`). They are hidden when used in a relationship and set to Summarize By none. | Recommended default (`hiddenTechnicalColumns`, `summarization`) |
| Sort-by helper columns end in `Sort` or `Sort Order` and are hidden (pattern `(?i)sort\s*(order|key|by)?$`). | Recommended default |
| Technical columns that start with `_` are hidden (pattern `(?i)^_`). | Recommended default |
| Identifier names such as `Project ID`, `Job Number`, `Cost Code`, `WBS Code` are text (`dataTypes.identifierNamePatterns`). | Recommended default |
| No type prefixes (`str_`, `col_`) and no abbreviations the business does not use. | Guidance (not machine-enforced) |

### 1.3 Tables

Tables cannot be placed in folders. Use a naming prefix to group them.

| Kind | Convention | Examples | Tier |
|---|---|---|---|
| Fact | `Fact <Subject>` | `Fact Cost`, `Fact Schedule` | Guidance (not machine-enforced) |
| Dimension | `Dim <Subject>` | `Dim Project`, `Dim Date` | Guidance (not machine-enforced) |
| Bridge | `Bridge <A> <B>` | `Bridge Project Cost Code` | Guidance (not machine-enforced) |
| Measure-only | `Measures` or `<Subject> Measures` | `Cost Measures` | Guidance (not machine-enforced) |
| Parameter | `<Subject> Parameter` | `Metric Parameter` | Guidance (not machine-enforced) |

Do not rename existing tables in a shared model without approval; report bindings and DAX depend on them (`semanticModel.preserve`).

### 1.4 Display folders (SM-005) - Mandatory

| Rule | Config |
|---|---|
| Every measure has a folder. | `displayFolders.requiredForMeasures` |
| Path matches the regex `^[0-9A-Za-z][0-9A-Za-z &%/\-\.]*( - [0-9A-Za-z &%/\-\.]+)?(\\[0-9A-Za-z][0-9A-Za-z &%/\-\.]*)*$`. | `displayFolders.regex` |
| Nested folders are separated by `\`. | `displayFolders.separator` |
| Use the form `NN - Name`, for example `01 - Base Measures`. Allowed characters are letters, digits, space, `&`, `%`, `/`, `-` and `.`; underscores and parentheses are not allowed. | `displayFolders.regex` |
| Adapt the template; no empty or irrelevant folders. | `displayFolders.preferredTemplate`, `templateNote` |

Template: `01 - Base Measures`, `02 - Financial`, `03 - Schedule`, `04 - Performance KPIs`, `05 - Time Intelligence`, `06 - Variance Analysis`, `07 - Conditional Formatting`, `08 - Dynamic Titles`, `09 - Helper Measures`. Nested example: `02 - Financial\Cost`.

### 1.5 Parameters and calculation groups

| Rule | Tier |
|---|---|
| Field parameters and what-if parameters: `<Subject> Parameter`; their member labels are business-friendly. | Guidance (not machine-enforced) |
| Calculation groups: `<Subject> Calculation` (for example `Time Calculation`) with items named for the result (`YTD`, `Prior Year`). | Guidance (not machine-enforced) |

## 2. Report objects

### 2.1 Reports

`<Domain> - <Purpose>` in Title Case, for example `Project Controls - Cost Overview`. One report name per workspace; no version numbers or "final". Guidance (not machine-enforced).

### 2.2 Pages

| Rule | Tier |
|---|---|
| Display name is a short business title in Title Case: `Executive Summary`, `Cost Detail`. | Guidance (not machine-enforced) |
| The PBIR page folder and `name` property are generated ids; the display name is `displayName` in `page.json`. Do not rename folders by hand. | Guidance (not machine-enforced) |
| Drill-through pages: `<Subject> Detail`. Tooltip pages: `Tooltip - <Subject>`. | Guidance (not machine-enforced) |
| Page title text on the page matches the page display name. | Guidance (not machine-enforced) |

### 2.3 Visuals

The `name` in `visual.json` is a 20-character hexadecimal id generated by Power BI or tooling. It is **not** a human-readable name and must not be edited for readability.

| Where the human name lives | Use |
|---|---|
| Visual title (`visualContainerObjects.title`) | Visible name for readers, per [08](08-accessibility.md) |
| Alt text (`visualContainerObjects.general.altText`) | Description for screen readers; can start with the visual's purpose |
| Annotation | Where the schema supports an annotation on the visual, use it for a technical label such as `Cost by cost code - bar`. Confirm with SC-001 that the schema accepts it. |

Tier: Guidance (not machine-enforced). Validation messages identify a visual by its id plus its title when present.

### 2.4 Bookmarks

Display name `<Page> - <Purpose>`, for example `Cost Detail - Reset Filters`, `Executive Summary - Table View`. Bookmark ids in `bookmarks/` are generated. Use the same name wherever the bookmark is referenced by a button or navigator. Guidance (not machine-enforced).

## 3. Themes

| Item | Convention | Tier |
|---|---|---|
| Source theme in this repository | `themes/enterprise-powerbi-theme.json` (the path named in `tokenSet.paletteOverride`). Edit it together with `design-tokens.json`. | Mandatory (kept in sync) |
| Theme file registered in a report | `EnterpriseTheme-<guid>.json`, where `<guid>` is a new GUID for each changed version. | Guidance (not machine-enforced) |
| Why | Power BI Desktop can cache a custom theme by file name; a changed theme that keeps the same file name may not be reloaded. A new name for each change avoids that. | Guidance (not machine-enforced) |
| Verification | After changing a theme, reopen the report and confirm the colors and fonts applied. TH-001 checks that the theme is registered. | Requires manual verification (visual result); TH-001 (registration) |

Do not edit palette values locally on a report (`tokenSet.paletteOverride`).

## 4. Repository files and folders

| Item | Convention | Example |
|---|---|---|
| Standards | `NN-kebab-case.md`, two-digit sequence | `06-semantic-model.md` |
| Config | `kebab-case.json` | `design-tokens.json` |
| Scripts | `kebab-case.py` | `validate-report.py` |
| Folders | lowercase, hyphenated | `standards`, `config`, `scripts`, `validation-results` |
| Validation output | One JSON per run, named for the target and run date | `validation-results/cost-overview-2026-12-07.json` |
| Exceptions | `config/approved-exceptions.json` | n/a |

All of this is Guidance (not machine-enforced). Keep path lengths short because the project lives under OneDrive.

## 5. Git

| Item | Convention |
|---|---|
| Branches | `feature/<short-description>`, `fix/<short-description>`, `standards/<topic>`; lowercase, hyphens. |
| Commits | Imperative mood, subject up to about 72 characters, for example `Add cost overview page layout`. Body explains why. Reference the ticket or check ID when relevant (`Fix VZ-004 grid alignment on Cost Detail`). |
| Pull requests | Include the validation result summary (score, coverage, NOT VERIFIED list). |
| Config changes | Changes to `config/*.json` and the theme file go in the same pull request, with a reason. |

Guidance (not machine-enforced).

## Validation

| Check ID | Area | Tier |
|---|---|---|
| SM-001 | Measure name | Mandatory |
| SM-005 | Display folder | Mandatory |
| SM-009 | Hidden technical columns (name patterns) | Recommended default |
| SM-007, SM-013 | Identifier data type and summarization (name patterns) | Recommended default |
| TH-001 | Theme registered | Tier set by script |

## Do not

- Do not use the prefixes `m_`, `msr_`, `Measure `, `calc_` or `tmp_` on measures.
- Do not use `[` or `]` or double spaces in measure names.
- Do not start a measure name with a symbol or lowercase letter (for example `% Complete`).
- Do not rename visual ids, page folders or bookmark ids by hand.
- Do not rename existing tables, columns or measures in a shared model without approval.
- Do not reuse an old theme file name after changing the theme.
- Do not put version numbers or "final" in report names.
