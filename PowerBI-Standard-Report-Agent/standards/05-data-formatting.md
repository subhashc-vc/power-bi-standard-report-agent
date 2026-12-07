# 05 - Data Formatting Standards

## Purpose

Defines how numbers, currency, percentages, dates, durations and identifiers are formatted so the same metric reads the same on every visual and page, and so formatting never changes the data. Formatting lives in the semantic model (format strings), not in text conversion. This document explains the config; it never redefines a format string. If a value here disagrees with the JSON, the JSON wins.

## Config source

| Topic | JSON path |
|---|---|
| Format strings, data types, tiers | `config/data-format-standards.json` -> `formats.*` |
| Negative, zero, missing, identifier, precision, units rules | `valueRules.*` |
| Format by metric | `metricFormats.*` |
| Percentage measure name patterns | `percentageMeasureNamePatterns` |
| Naming, descriptions, folders | `semanticModel.naming`, `semanticModel.descriptions`, `semanticModel.displayFolders` |
| Format string requirement | `semanticModel.formatStrings` |
| Data types, summarization, DAX, date table | `semanticModel.dataTypes`, `semanticModel.summarization`, `semanticModel.dax`, `semanticModel.dateTable` |
| Things that must be preserved | `semanticModel.preserve` |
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

Format strings are Power BI and DAX custom format strings. The rendering examples in this document are informational and derived from the strings; they are not stored in the config.

---

## 1. Core principles

| Principle | Config path | Tier |
|---|---|---|
| Keep numeric measures numeric; format through `formatString`, not DAX `FORMAT()` | `$comment`; `semanticModel.dax.discouragedFunctions` | Mandatory |
| Every numeric measure and date column has a format string | `semanticModel.formatStrings.requiredForNumericMeasures`, `requiredForDateColumns` | Mandatory (SM-006) |
| Use the same decimal precision for the same metric on every visual and page | `valueRules.decimalPrecision` | Mandatory by this standard (no tier field in config) |
| Set explicit display units; avoid Auto where values are compared across visuals | `valueRules.displayUnits` | Mandatory by this standard (no tier field in config) |
| Never convert BLANK to 0 without understanding the business meaning | `valueRules.missing` | Mandatory |
| Never aggregate identifiers; keep them as strings with leading zeros | `valueRules.identifiers` | Mandatory |
| Do not change business logic for the sake of formatting | `semanticModel.preserve` | Mandatory by this standard |
| Preserve key data types | `semanticModel.dataTypes` | Recommended default (SM-007) |

Do not change the items in `semanticModel.preserve` when applying formats: existing business logic, relationships, row-level security roles, object-level security, data sources and report bindings.

## 2. Format catalog (`formats`)

Each row reproduces a `formats.<key>` entry. "Example" is informational.

| Key (`formats.<key>`) | Format string | Data type | Tier | Example |
|---|---|---|---|---|
| `wholeNumber` | `#,##0` | int64 | Mandatory | 1234567 shows 1,234,567 |
| `decimalNumber` | `#,##0.00` | double | Mandatory | 1234.5 shows 1,234.50 |
| `percentage` | `0.0%` | double | Mandatory | 0.4567 shows 45.7% |
| `currencyUSD` | `$#,##0.00` | decimal | Mandatory | 1234567.891 shows $1,234,567.89 |
| `currencyUSDWhole` | `$#,##0` | decimal | Allowed exception | 1234567.891 shows $1,234,568 |
| `financialSummaryThousands` | `$#,##0.0,"K"` | not set in config | Mandatory | 1234567.891 shows $1,234.6K |
| `financialSummaryMillions` | `$#,##0.0,,"M"` | not set in config | Mandatory | 1234567.891 shows $1.2M |
| `financialSummaryBillions` | `$#,##0.0,,,"B"` | not set in config | Mandatory | 1234567890 shows $1.2B |
| `date` | `dd MMM yyyy` | dateTime | Mandatory | 05 Mar 2026 |
| `month` | `MMM yyyy` | dateTime | Mandatory | Mar 2026 |
| `year` | `yyyy` | int64 | Mandatory | 2026 |
| `dateTime` | `dd MMM yyyy HH:mm` | dateTime | Mandatory | 05 Mar 2026 14:30 |
| `durationDays` | `#,##0` | not set in config | Recommended default | 12.4 shows 12 |
| `durationHours` | `#,##0.0` | not set in config | Mandatory | 7.26 shows 7.3 |
| `ratio` | `0.00` | not set in config | Mandatory | 1.2345 shows 1.23 |
| `boolean` | Display `Yes` / `No` | Boolean | Recommended default | See section 7 |

Notes from the config:

- `currencyUSDWhole`: allowed for large dollar totals where cents add no meaning. Use consistently for the same metric.
- `financialSummaryThousands`, `Millions` and `Billions`: explicit unit letters. A trailing comma divides the displayed value by 1,000 without changing the stored value. Each string is Mandatory when that unit is chosen; `metricFormats.financialMeasures` names Millions as the default. Pick one unit per metric and do not switch units between visuals.
- `durationDays`: whole number unless fractional days are meaningful; then use `#,##0.0`.
- `boolean`: display text through a descriptive column or a SWITCH-based label measure only when text display is required. Keep the underlying Boolean for filtering.
- Percent: a ratio stored as 0.4567 and formatted `0.0%` displays 45.7%. Do not multiply by 100.

## 3. Value rules (`valueRules`)

| Rule | Standard | Config path | Tier |
|---|---|---|---|
| Negative values | Leading minus (for example -1,234.0). No parentheses and no red-only signaling unless a business requirement exists | `valueRules.negativeValues` (`LeadingMinus`) | Mandatory |
| Zero | Show an actual numeric zero, not blank or a dash | `valueRules.zero` | Mandatory |
| Missing | Blank or N/A according to business meaning. Do not convert BLANK to 0 without understanding the business meaning | `valueRules.missing` | Mandatory |
| Identifiers | Data type string; keep leading zeros; never aggregate | `valueRules.identifiers` (`preserveLeadingZeros`, `neverAggregate`, `dataType`) | Mandatory |
| Decimal precision | Same precision for the same metric on every visual and page | `valueRules.decimalPrecision` | Mandatory by this standard |
| Display units | Explicit display units; avoid Auto where values are compared across visuals | `valueRules.displayUnits` | Mandatory by this standard |

Negative values and status: the sign does not decide good or bad. Use a status measure for favorable or unfavorable (see [03-color-palette.md](03-color-palette.md)).

Missing values: use blank when the value does not exist (a project with no schedule date) and "N/A" text when the reader needs an explicit marker. Pair a "Not available" color with text (never color alone). A true zero (no cost incurred) stays 0. Visual properties that control blank display: `objects.value.showBlankAs` (`cardVisual`), `objects.labels.showBlankAs` (charts), `objects.referenceLabelValue.showBlankAs`. Leave the default unless the business meaning is confirmed.

## 4. Formats by metric (`metricFormats`)

| Metric group (`metricFormats.<key>`) | Format reference | Format string | Tier | Notes |
|---|---|---|---|---|
| `currency` | `currencyUSD` | `$#,##0.00` | Mandatory | Use `currencyUSDWhole` only where allowed (section 2) |
| `multiCurrency` | n/a | Dynamic format string or a currency column | Recommended default | Show the ISO currency code in the title or a column when more than one currency appears. Do not sum across currencies without conversion |
| `financialMeasures` | `financialSummaryMillions` | `$#,##0.0,,"M"` | Mandatory | Summary financial measures; Thousands and Billions are available when scale demands |
| `percentages` | `percentage` | `0.0%` | Mandatory | |
| `counts` | `wholeNumber` | `#,##0` | Mandatory | |
| `quantities` | `wholeNumber` | `#,##0` | Mandatory | A quantity that is fractional by nature needs a documented format decision |
| `ratios` | `ratio` | `0.00` | Mandatory | |
| `rates` | `percentage` | `0.0%` | Mandatory | |
| `durationDays` | `durationDays` | `#,##0` | Recommended default | `#,##0.0` when fractional days matter |
| `durationHours` | `durationHours` | `#,##0.0` | Mandatory | |
| `dates` | `date` | `dd MMM yyyy` | Mandatory | |
| `fiscalPeriods` | n/a | Label column such as `FY2026 Q1` | Recommended default | Use a fiscal period label column from the date dimension, sorted with a numeric sort-by column |
| `dateTimes` | `dateTime` | `dd MMM yyyy HH:mm` | Mandatory | |
| `variance` | n/a | `#,##0.0;-#,##0.0;0.0` | Recommended default | Leading minus. Do not infer favorable or unfavorable from the sign; use a separate status measure |
| `scheduleMetrics` | n/a | Durations and float in whole days; percent complete `0.0%`; dates `dd MMM yyyy` | Recommended default | |
| `costMetrics` | `currencyUSD` | `$#,##0.00` | Mandatory | |
| `productivityMetrics` | n/a | `#,##0.00` | Recommended default | Units per hour or similar; keep one precision per metric |

Guidance (not machine-enforced): the `variance` string has no currency symbol or unit. For a currency variance use the matching currency format (for example `financialSummaryMillions`), which already shows a leading minus for negative values; keep one precision per metric. Use the same format on a card, its chart labels and its table column.

### 4.1 Percentage measures (`percentageMeasureNamePatterns`)

A measure whose name matches one of these patterns is expected to use the percentage format: `%`, `(?i)\bpct\b`, `(?i)percent`, `(?i)\bmargin\b`, `(?i)\brate\b`. Name percentage measures to match (for example `Cost Variance %`), set `formatString: 0.0%` and return a ratio, not a number multiplied by 100. A measure that matches by name but is not a percentage (for example a unit "rate" per hour) is a naming conflict; rename it or record an exception (see section 11).

### 4.2 Fiscal periods

- Provide a label column such as `FY2026 Q1` in the date table and a numeric sort-by column so labels sort chronologically, not alphabetically (Recommended default).
- Hide the sort-by column (`semanticModel.hiddenTechnicalColumns.mustHideSortByTargets`, SM-009).
- Mark the date table with data category Time (`semanticModel.dateTable`, SM-014).
- Fiscal label columns are text; do not use them for date arithmetic.

### 4.3 Schedule, cost and productivity

- Schedule: durations and float in whole days (`#,##0`), percent complete `0.0%`, dates `dd MMM yyyy`.
- Cost: `$#,##0.00` for detailed cost, and the K, M or B formats for summaries.
- Productivity: `#,##0.00` with one precision per metric (units per hour and similar).

## 5. Display units and decimals in visuals

| Rule | Detail | Tier |
|---|---|---|
| Format string from the model | Visuals inherit the measure's `formatString`. Do not re-type a custom format in a visual unless a documented reason exists (`value.customFormatString`, `labels.valueCustomFormatString` exist) | Guidance (not machine-enforced) |
| Display units explicit | Set `labelDisplayUnits` (axes, labels, card value) deliberately. Verified enum values: `0`, `1`, `1000`, `1000000`, `1000000000`, `1000000000000`, `-1`; by Power BI convention `0` is Auto and `1` is None (confirm in Desktop). Do not use Auto where values are compared across visuals | Mandatory by this standard |
| Avoid double scaling | When the format string already scales (for example `$#,##0.0,,"M"`), set display units to None so the value is not scaled twice | Guidance (not machine-enforced) |
| Decimals | Use `labelPrecision` (or the format string) so every visual of a metric shows the same decimals | Mandatory by this standard |
| Dates | `dd MMM yyyy`; axis labels for monthly grain use `MMM yyyy` | Mandatory |

## 6. Semantic model implementation

Apply the format where the measure or column is defined. Use TMDL `formatString` for a static format and `formatStringDefinition` for a dynamic format string.

### 6.1 Static format string (TMDL)

```tmdl
/// Total cost in USD, summed from the Cost table in the current filter context. Shown in millions on summary cards.
measure 'Total Cost' = SUM(Cost[Amount])
    formatString: $#,##0.0,,"M"
    displayFolder: 02 - Financial
```

Required by the other model standards for every measure you add: a name that matches `semanticModel.naming.measureNameRegex`, a description of at least 20 characters (`semanticModel.descriptions`, written as a `///` line above the object in TMDL), a display folder (`semanticModel.displayFolders`, for example `02 - Financial`) and a format string (`semanticModel.formatStrings`).

Percentage measure that keeps blank when the denominator is blank or zero (DIVIDE returns BLANK, not an error and not 0):

```tmdl
/// Cost variance as a percentage of budget; blank when no budget exists so missing budgets are not shown as 0.
measure 'Cost Variance %' = DIVIDE([Actual Cost] - [Budget Cost], [Budget Cost])
    formatString: 0.0%
    displayFolder: 06 - Variance Analysis
```

Columns: identifiers stay text, dates carry the date format, and key columns do not summarize.

```tmdl
column 'Project Number'
    dataType: string
    summarizeBy: none
    sourceColumn: ProjectNumber

column 'Date'
    dataType: dateTime
    formatString: dd MMM yyyy
    summarizeBy: none
    sourceColumn: Date
```

### 6.2 Dynamic format string (DAX)

Use a dynamic format string when the format must change with the filter context, for example a user-selected display unit or a currency. The measure stays numeric; only the format changes.

Selected display unit, using the standard K, M and B strings so one visual never mixes units. The quote characters inside the DAX strings are doubled.

```dax
SWITCH (
    SELECTEDVALUE ( 'Display Unit'[Unit], "M" ),
    "K", "$#,##0.0,""K""",
    "M", "$#,##0.0,,""M""",
    "B", "$#,##0.0,,,""B""",
    "$#,##0.00"
)
```

In TMDL the expression is attached to the measure with `formatStringDefinition`:

```tmdl
/// Total cost in USD whose display unit (K, M or B) follows the Display Unit selection; the value stays numeric.
measure 'Total Cost (Selected Unit)' = SUM(Cost[Amount])
    displayFolder: 02 - Financial
    formatStringDefinition =
            SWITCH (
                SELECTEDVALUE ( 'Display Unit'[Unit], "M" ),
                "K", "$#,##0.0,""K""",
                "M", "$#,##0.0,,""M""",
                "B", "$#,##0.0,,,""B""",
                "$#,##0.00"
            )
```

Multi-currency (`metricFormats.multiCurrency`): drive the symbol from a currency dimension and still show the ISO code in the title or a column.

```dax
SWITCH (
    SELECTEDVALUE ( 'Currency'[ISO Code] ),
    "USD", "$#,##0.00",
    "EUR", "€#,##0.00",
    "GBP", "£#,##0.00",
    "#,##0.00"
)
```

Dynamic format string behavior depends on the Power BI version and the visual; confirm in Desktop. Do not sum across currencies without conversion.

### 6.3 What not to do with `FORMAT()`

```dax
-- Avoid: returns text, so it cannot be sorted, aggregated or re-formatted
Total Cost Label = FORMAT ( SUM ( Cost[Amount] ) / 1000000, "$#,##0.0" ) & "M"
```

`FORMAT()` converts a number to text (SM-010 flags `\bFORMAT\s*\(`). It is acceptable only when a text label is the intended output, such as a dynamic title in the `08 - Dynamic Titles` folder. For numbers use `formatString` or a dynamic format string.

## 7. Boolean, identifiers and fiscal labels

| Item | Standard | Tier |
|---|---|---|
| Boolean display | Show `Yes` / `No` through a descriptive column or a SWITCH-based label measure only when text is required. Keep the underlying Boolean column for filtering | Recommended default |
| Identifier data type | Columns matching `semanticModel.dataTypes.identifierNamePatterns` (project, job, contract, cost code, WBS plus id, number, no, code) are string | Recommended default (SM-007) |
| Identifier summarization | Key and ID columns use `summarizeBy: none` (`semanticModel.summarization`) | Recommended default (SM-013) |
| Identifier aggregation | Never sum, average or otherwise aggregate identifier values. A count of distinct projects is an explicit count measure, not an aggregation of the identifier | Mandatory (`valueRules.identifiers.neverAggregate`) |
| Leading zeros | Preserve (`preserveLeadingZeros`): do not convert to a number type, and do not strip zeros in Power Query steps | Mandatory |
| Hidden technical columns | Hide surrogate keys and sort-by columns; do not hide business identifiers users filter on | Recommended default (SM-009) |
| Key data types | Keep key columns and their relationship partners at the same data type | Recommended default (SM-007, SM-015) |

## 8. Rules for visuals

- Display the model format; do not retype formats per visual.
- Keep numeric text right-aligned and text and dates left-aligned (see [02-typography.md](02-typography.md)).
- Use the same unit and decimals on a KPI card, its chart labels and its table column.
- Axis titles state the unit when it is not obvious ("USD, millions").
- Do not use parentheses for negatives and do not color negatives red by default.
- In a multi-currency visual show the ISO code and do not total across currencies.
- Show blank, "N/A" or 0 only as the business meaning dictates (section 3).

## 9. Data types by purpose (`semanticModel.dataTypes`)

Allowed types: `string`, `int64`, `double`, `decimal`, `dateTime`, `boolean`, `binary`.

| Use | Type | Notes |
|---|---|---|
| Counts, years | int64 | `wholeNumber`, `year` |
| General decimals, ratios, percentages | double | `decimalNumber`, `percentage` |
| Currency | decimal | `currencyUSD`, `currencyUSDWhole` |
| Dates and date-times | dateTime | `date`, `month`, `dateTime` |
| Identifiers and codes with leading zeros | string | `valueRules.identifiers.dataType` |
| Flags | boolean | Display text through a label column |

## 10. Preserving numeric types

- Do not use `FORMAT()`, text concatenation or `VALUE()` round trips on measures that feed visuals or other measures.
- Do not change a column's data type to alter its appearance. Change `formatString`.
- Do not rewrite a division as a different expression to change its appearance; use `DIVIDE()` for variable denominators (`semanticModel.dax.divisionRule`, SM-012).
- Do not add `ALL`, `REMOVEFILTERS` or `ALLEXCEPT` just to change a number's appearance; they alter filter context (SM-011).

## 11. Exceptions

| Situation | Treatment | Tier |
|---|---|---|
| Whole-dollar totals | Use `currencyUSDWhole` (`$#,##0`) consistently for that metric | Allowed exception (`formats.currencyUSDWhole`) |
| Fractional days | `#,##0.0` instead of `#,##0` | Allowed (`formats.durationDays.note`) |
| Percent-named measure that is not a percentage | Rename or record an approved exception | Allowed exception |
| Fractional quantities | Document the format decision; config maps quantities to `wholeNumber` | Allowed exception |
| Parentheses or red-only negative signaling | Only with a documented business requirement | Allowed exception (`valueRules.negativeValues.note`) |
| Text label from `FORMAT()` | Only when text is the intended output, such as a title | Allowed exception |

Exceptions are recorded in `config/approved-exceptions.json`.

## Validation

| Check ID | What it verifies | Tier |
|---|---|---|
| SM-006 | Numeric measures and date columns have a format string | Mandatory (`semanticModel.formatStrings.tier`) |
| SM-007 | Data types are allowed; identifiers are strings | Recommended default |
| SM-010 | No `FORMAT()` that converts numbers to text | Recommended default (`semanticModel.dax.tier`) |
| SM-012 | `DIVIDE()` used instead of `/` for variable denominators | Recommended default |
| SM-013 | Key and ID columns summarize by none | Recommended default |
| SM-014 | Date table is marked with data category Time | Recommended default |
| SM-009 | Sort-by and key columns are hidden | Recommended default |
| SM-001, SM-002, SM-005 | New measures follow naming, description and display folder rules | Mandatory |
| SM-011 | Filter-removing functions flagged for review | Recommended default |
| TY-* | Font sizes on value text (see [02-typography.md](02-typography.md)) | Mandatory |

Not checked automatically (Requires manual verification): same precision across visuals and pages, explicit display units in every visual, "blank is not zero" business meaning, rendering of dynamic format strings in Desktop.

## Do not

- Do not use `FORMAT()` to format numbers that feed visuals; it returns text.
- Do not turn blanks into 0 (for example `+ 0` or `COALESCE(..., 0)`) without a confirmed business meaning.
- Do not sum, average or otherwise aggregate identifiers; do not store them as numbers.
- Do not strip leading zeros from project, job, contract, cost code or WBS identifiers.
- Do not use different decimals or units for the same metric on different visuals or pages.
- Do not use Auto display units where values are compared across visuals.
- Do not use parentheses or red-only signaling for negatives unless a business requirement exists.
- Do not change business logic, relationships, security roles, data sources or report bindings to achieve a format.
- Do not total across currencies without conversion, or omit the ISO code when several currencies appear.
- Do not retype format strings in visuals when the model already defines them.
