# 06 - Semantic Model Standards

## Purpose

Defines how semantic models behind standardized reports are structured, named, documented and formatted. The goal is a model that is predictable for report authors, safe to extend, and checkable by `scripts/validate-semantic-model.py`.

Standard operating rule: **reuse before you create, and never change existing relationships, security or business logic without approval.**

## Config source

| Topic | JSON path |
|---|---|
| Naming, descriptions, folders, format strings | `config/data-format-standards.json` -> `semanticModel.naming`, `.descriptions`, `.displayFolders`, `.formatStrings` |
| Hidden technical columns | `semanticModel.hiddenTechnicalColumns` |
| Data types, summarization | `semanticModel.dataTypes`, `semanticModel.summarization` |
| Date table, relationships | `semanticModel.dateTable`, `semanticModel.relationships` |
| Objects that must be preserved | `semanticModel.preserve` |
| Number / date / identifier formats | `formats.*`, `valueRules.*`, `metricFormats.*`, `percentageMeasureNamePatterns` |
| Tier names | `config/design-tokens.json` -> `enforcementTiers` |

## Enforcement legend

| Tier label | `enforcementTiers` key | Validator outcome |
|---|---|---|
| **Mandatory** | `mandatory` | FAIL |
| **Recommended default** | `recommended` | WARNING unless an approved exception exists |
| **Allowed exception** | `allowedException` | Acceptable when listed in `config/approved-exceptions.json` |
| **Unsupported native property** | `unsupportedNative` | Design target; cannot be enforced through a native property |
| **Requires manual verification** | `manualVerification` | NOT VERIFIED until a person confirms |
| **Guidance (not machine-enforced)** | n/a | Advice not present in config; reviewed by people only |

Severity for the SM-* checks is assigned by the validator script, not by config. The config sets severities only for `visual-standards.json` `formattingRules`.

---

## 1. Model design

| Rule | Tier |
|---|---|
| Use a **star schema**: fact tables hold measurable events; dimension tables hold descriptive attributes; fact-to-dimension relationships are many-to-one. | Guidance (not machine-enforced) |
| **Fact tables**: numeric event data and foreign keys only. Keep descriptive text in dimensions. | Guidance (not machine-enforced) |
| **Dimension tables**: one row per member, unique key, descriptive attributes, hierarchies. | Guidance (not machine-enforced) |
| **Bridge tables**: use only to resolve a genuine many-to-many (for example a project-to-cost-code allocation). Document the bridge purpose and filter direction in the table description. | Guidance (not machine-enforced) |
| **Reuse existing objects.** Search the model for an existing measure, column or table before adding one. Never create a second measure that returns the same result under a different name. | Mandatory (`semanticModel.preserve` and the "never duplicate" rule; SM-001 name check supports detection) |
| **Preserve** existing business logic, relationships, row-level security roles, object-level security, data sources and report bindings. Change them only with documented approval. | Mandatory (`semanticModel.preserve`) |
| Prefer **measures** over calculated columns; avoid redundant calculated columns and calculated tables. Use a calculated column only when the value must be filtered, sliced, sorted or used in a relationship. | Guidance (not machine-enforced) |
| Create **explicit measures** for every value shown in a visual. Do not rely on implicit aggregation of numeric columns. | Guidance (not machine-enforced); see SM-013 for the summarization check |
| **Calculation groups** are appropriate when the same logic must apply across many base measures (for example time-intelligence variants). Do not use them to hide business logic that a plain measure would express. Creating a calculation group is a model change that needs approval in a shared model. | Guidance (not machine-enforced) |
| Table names: tables cannot be placed in folders. Group them by naming (see [12 - Naming conventions](12-naming-conventions.md)). | Unsupported native property |

## 2. Date dimension

| Rule | Config | Tier |
|---|---|---|
| The model has one date dimension that is a **marked date table**. | `semanticModel.dateTable.requireMarkedDateTable: true` | Recommended default |
| The date table `dataCategory` is `Time`. | `semanticModel.dateTable.dataCategory: "Time"` | Recommended default |
| Fiscal period labels (for example `FY2026 Q1`) live in a date-dimension column and are sorted by a numeric sort-by column. | `metricFormats.fiscalPeriods` | Recommended default |
| Date columns carry a format string. | `semanticModel.formatStrings.requiredForDateColumns: true` | Mandatory |
| Relate fact dates to the date dimension; keep additional date roles as inactive relationships activated with `USERELATIONSHIP` (see section 4). | n/a | Guidance (not machine-enforced) |

Validated by **SM-014**.

```tmdl
table 'Dim Date'
	dataCategory: Time

	column Date
		dataType: dateTime
		isKey
		formatString: dd MMM yyyy
		summarizeBy: none

	column 'Month Label'
		dataType: string
		sortByColumn: 'Month Number'
		summarizeBy: none

	column 'Month Number'
		dataType: int64
		isHidden
		summarizeBy: none
```

## 3. Columns

### 3.1 Data types

| Rule | Config | Tier |
|---|---|---|
| Allowed data types: `string`, `int64`, `double`, `decimal`, `dateTime`, `boolean`, `binary`. | `semanticModel.dataTypes.allowed` | Recommended default |
| **Identifiers are text** so leading zeros survive. Columns matching `(?i)(project|job|contract|cost\s*code|wbs).*(id|number|no|code)$` must be `string`. | `semanticModel.dataTypes.identifierNamePatterns`, `identifierMustBeString`; `valueRules.identifiers` (`preserveLeadingZeros: true`, `dataType: "string"`) | Recommended default for the name pattern; Mandatory for identifiers per `valueRules.identifiers` |
| Identifiers are never aggregated. | `valueRules.identifiers.neverAggregate: true` | Mandatory |
| Numeric measures keep a numeric data type. Format through `formatString`, not DAX `FORMAT()`. | `data-format-standards.json` `$comment`; `semanticModel.dax.discouragedFunctions` | Mandatory |

Validated by **SM-007**.

### 3.2 Default summarization

Key and identifier columns set `summarizeBy: none`. Config pattern: `(?i)(^|[\s_])(id|key|sk|number|no|code)$` (`semanticModel.summarization.keyAndIdNamePatterns`, `keyAndIdColumnsSummarizeBy: "none"`). **Recommended default.** Validated by **SM-013**.

### 3.3 Hidden technical columns

Hide columns that report authors should never drag onto a visual.

| Rule | Config | Tier |
|---|---|---|
| Hide columns that match any of the three name patterns below. | `semanticModel.hiddenTechnicalColumns.namePatterns` | Recommended default |
| Hide columns used in a relationship. | `mustHideWhenUsedInRelationship: true` | Recommended default |
| Hide columns that are the target of a `sortByColumn`. | `mustHideSortByTargets: true` | Recommended default |
| Do not hide business identifiers that users filter on. Confirm before hiding. | `hiddenTechnicalColumns.note` | Recommended default |

Name patterns: `(?i)(^|[\s_])(key|sk|guid|rowid)$`, `(?i)sort\s*(order|key|by)?$`, `(?i)^_`.

Validated by **SM-009**.

### 3.4 Sort-by columns, data categories, hierarchies

| Rule | Tier |
|---|---|
| Text columns with a natural order (month name, fiscal period, status) use `sortByColumn` pointing to a numeric column. The target is hidden (section 3.3). | Guidance (not machine-enforced); hiding of targets is Recommended default |
| Set data categories where Power BI needs them (for example `City`, `StateOrProvince`, `Country`, `Latitude`, `Longitude`, `WebUrl`, `ImageUrl`). Do not set a category that does not describe the data. | Guidance (not machine-enforced) |
| Define hierarchies (for example Year > Quarter > Month > Date) on the dimension that owns the levels. Name the hierarchy for the drill path. | Guidance (not machine-enforced) |

### 3.5 Format strings

Numeric measures and date columns need a `formatString`. Use the standard strings from `formats.*`:

| Metric kind | `metricFormats` key -> `formats` key | Format string | Tier |
|---|---|---|---|
| Counts, quantities | `counts`, `quantities` -> `wholeNumber` | `#,##0` | Mandatory |
| Decimals | `decimalNumber` | `#,##0.00` | Mandatory |
| Percentages, rates | `percentages`, `rates` -> `percentage` | `0.0%` | Mandatory |
| Currency, cost | `currency`, `costMetrics` -> `currencyUSD` | `$#,##0.00` | Mandatory |
| Large dollar totals | `currencyUSDWhole` | `$#,##0` | Allowed exception (use consistently per metric) |
| Financial summaries | `financialSummaryThousands` / `Millions` / `Billions` | `$#,##0.0,"K"` / `$#,##0.0,,"M"` / `$#,##0.0,,,"B"` | Mandatory (`metricFormats.financialMeasures` -> `financialSummaryMillions`) |
| Dates | `dates` -> `date` | `dd MMM yyyy` | Mandatory |
| Months / years / date-times | `month` / `year` / `dateTime` | `MMM yyyy` / `yyyy` / `dd MMM yyyy HH:mm` | Mandatory |
| Duration (days) | `durationDays` | `#,##0` (use `#,##0.0` if fractional days matter) | Recommended default |
| Duration (hours) | `durationHours` | `#,##0.0` | Mandatory |
| Ratios | `ratio` | `0.00` | Mandatory |
| Variance | `variance` | `#,##0.0;-#,##0.0;0.0` | Recommended default |
| Productivity | `productivityMetrics` | `#,##0.00` | Recommended default |

Value rules: negatives use a leading minus (`valueRules.negativeValues`); zero displays as a real zero; BLANK is not converted to 0 unless the business meaning is understood (`valueRules.missing`); one decimal precision per metric on every visual and page (`valueRules.decimalPrecision`).

Measures whose names match `percentageMeasureNamePatterns` (`%`, `(?i)\bpct\b`, `(?i)percent`, `(?i)\bmargin\b`, `(?i)\brate\b`) are expected to use the `percentage` format. This is a name heuristic; confirm against the measure's meaning.

Validated by **SM-006**; **SM-010** flags DAX `FORMAT()`.

## 4. Relationships

| Rule | Config | Tier |
|---|---|---|
| Prefer **single-direction** cross-filtering (dimension filters fact). | `relationships.preferSingleDirectionCrossFilter: true` | Recommended default |
| **Both-direction** filtering needs approval. Record who approved and why (use `approved-exceptions.json` for SM-015). | `relationships.bothDirectionNeedsApproval: true` | Recommended default; Allowed exception when approved |
| Many-to-one from fact to dimension is the default cardinality. Many-to-many needs a documented reason. | n/a | Guidance (not machine-enforced) |
| One **active** relationship per table pair; extra date roles are **inactive** and used through `USERELATIONSHIP`. | n/a | Guidance (not machine-enforced) |
| Do not change existing relationships without approval. | `semanticModel.preserve` | Mandatory |
| Hide relationship key columns (section 3.3). | `mustHideWhenUsedInRelationship` | Recommended default |

Validated by **SM-015**.

```tmdl
relationship 4f1c0a9e-0000-0000-0000-000000000001
	fromColumn: 'Fact Cost'.'Project Key'
	toColumn: 'Dim Project'.'Project Key'

relationship 4f1c0a9e-0000-0000-0000-000000000002
	isActive: false
	fromColumn: 'Fact Cost'.'Approved Date'
	toColumn: 'Dim Date'.Date
```

Bi-directional (needs approval):

```tmdl
relationship 4f1c0a9e-0000-0000-0000-000000000003
	crossFilteringBehavior: bothDirections
	fromColumn: 'Bridge Project Cost Code'.'Project Key'
	toColumn: 'Dim Project'.'Project Key'
```

## 5. Measures

### 5.1 Names

| Rule | Config | Tier |
|---|---|---|
| Name matches `^[A-Z0-9][^\[\]]{0,79}$`: starts with a capital letter or digit, no square brackets, at most 80 characters. | `semanticModel.naming.measureNameRegex` | Mandatory |
| No forbidden prefix: `m_`, `msr_`, `Measure `, `calc_`, `tmp_`. | `naming.forbiddenMeasurePrefixes` | Mandatory |
| No `[` or `]`, and no double spaces. | `naming.forbiddenNameCharacters`, `forbiddenNameSubstrings` | Mandatory |
| Use business-friendly words with spaces (for example `Total Actual Cost`). | `naming.measureNameRegexNote` | Mandatory |

Validated by **SM-001**. See [12 - Naming conventions](12-naming-conventions.md).

### 5.2 Display folders

| Rule | Config | Tier |
|---|---|---|
| Every measure has a display folder. | `displayFolders.requiredForMeasures: true` | Mandatory |
| Nested folders use the `\` separator. | `displayFolders.separator` | Mandatory |
| Folder path matches `displayFolders.regex`. | `displayFolders.regex` | Mandatory |
| Start from the template below and **adapt** it to the domain. Do not create empty or irrelevant folders. | `displayFolders.preferredTemplate`, `templateNote` | Recommended default for the template; Mandatory for presence and regex |
| Display folders apply to **measures, columns and hierarchies**. Tables cannot be grouped in folders; use table naming instead. | n/a | Unsupported native property |

Template (`preferredTemplate`):

| Folder | Typical contents |
|---|---|
| `01 - Base Measures` | Simple sums, counts, distinct counts that other measures build on |
| `02 - Financial` | Cost, budget, revenue, margin measures |
| `03 - Schedule` | Durations, float, percent complete |
| `04 - Performance KPIs` | Index, rate and target-based KPIs |
| `05 - Time Intelligence` | YTD, prior period, rolling windows |
| `06 - Variance Analysis` | Actual vs budget/forecast/prior |
| `07 - Conditional Formatting` | Measures that return colors or status codes for formatting |
| `08 - Dynamic Titles` | Text measures for titles and subtitles (see [11](11-navigation-and-interactions.md)) |
| `09 - Helper Measures` | Intermediate measures not shown to report authors; hide them |

Validated by **SM-005**.

### 5.3 Descriptions

Every **measure**, **calculated column** and **calculated table** has a description of at least 20 characters (`semanticModel.descriptions.requiredFor`, `minimumLength: 20`). **Mandatory.**

A useful description covers (per `descriptions.note` and the model-documentation guidance):

| Element | Content |
|---|---|
| Business purpose | Why the object exists and who uses it |
| Calculation logic | Plain-language summary of the DAX |
| Business definition | The agreed definition; cite the owner or source |
| Filters | Filters applied or deliberately removed |
| Unit | Currency, days, %, count |
| Dependencies | Measures, columns or tables it relies on |
| Assumptions | Anything taken as given |

**Do not invent business definitions.** If the purpose cannot be determined from the model or from a stakeholder, write a factual technical description and flag the object (for example in the review notes: "Definition not confirmed - owner to review"). The descriptions rule says to flag such objects instead of inventing a definition.

Validated by **SM-002** (measures), **SM-003** (calculated columns), **SM-004** (calculated tables).

### 5.4 TMDL example

In TMDL, a description is written as `///` doc-comment lines placed **directly above** the object declaration. `displayFolder` and `formatString` are **indented properties** of the measure.

```tmdl
table 'Fact Cost'

	/// Total actual cost in USD for the filtered projects and periods.
	/// Logic: sum of Actual Cost. Filters: none removed; respects project and date filters.
	/// Unit: USD. Depends on: 'Fact Cost'[Actual Cost]. Definition owner: to be confirmed.
	measure 'Total Actual Cost' = SUM('Fact Cost'[Actual Cost])
		formatString: $#,##0.00
		displayFolder: 01 - Base Measures

	/// Share of budget consumed by actual cost. Unit: percent. Blank when budget is zero or blank.
	/// Depends on: Total Actual Cost, Total Budget.
	measure 'Budget Consumed %' =
			DIVIDE ( [Total Actual Cost], [Total Budget] )
		formatString: 0.0%
		displayFolder: 04 - Performance KPIs
```

Notes: confirm exact `formatString` quoting when you save from Power BI Desktop's TMDL view, because strings with quotes such as `$#,##0.0,,"M"` may be serialized differently. Properties like `lineageTag` are added by tooling and omitted here.

Calculated column and calculated table (descriptions required):

```tmdl
	/// Cost variance per row (actual minus budget) in USD, for row-level sorting in tables.
	/// Depends on: Actual Cost, Budget Cost.
	column 'Cost Variance' = 'Fact Cost'[Actual Cost] - 'Fact Cost'[Budget Cost]
		dataType: decimal
		formatString: $#,##0.00
		summarizeBy: none
```

## 6. Security

| Rule | Tier |
|---|---|
| Never modify **row-level security** roles, filters or membership without approval. | Mandatory (`semanticModel.preserve`) |
| Never modify **object-level security** without approval. | Mandatory (`semanticModel.preserve`) |
| Test new measures and relationships under each existing role before delivery. | Requires manual verification |

## Validation

| Check ID | Area |
|---|---|
| SM-001 | Measure name |
| SM-002 | Measure description |
| SM-003 | Calculated column description |
| SM-004 | Calculated table description |
| SM-005 | Display folder |
| SM-006 | Format string |
| SM-007 | Data type |
| SM-008 | Field reference |
| SM-009 | Hidden technical field |
| SM-010 | DAX `FORMAT()` use |
| SM-013 | Summarization |
| SM-014 | Date table |
| SM-015 | Relationships |

SM-011 and SM-012 are covered in [07 - DAX standards](07-dax-standards.md). Full checklist: [10 - Validation checklist](10-validation-checklist.md).

**Requires manual verification:** business correctness of definitions, RLS/OLS behavior, whether a calculation group is warranted, star-schema design quality.

## Do not

- Do not duplicate an existing measure, column or table.
- Do not add calculated columns or tables when a measure is enough.
- Do not store identifiers as numbers or aggregate them.
- Do not use `FORMAT()` to format numeric measures.
- Do not change relationships, RLS, OLS, data sources or report bindings without approval.
- Do not enable bi-directional filtering without approval.
- Do not invent business definitions in descriptions.
- Do not create empty or irrelevant display folders.
- Do not hide business identifiers that users filter on without confirming.
