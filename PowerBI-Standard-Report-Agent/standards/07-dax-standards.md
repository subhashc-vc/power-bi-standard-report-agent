# 07 - DAX Standards

## Purpose

Rules for writing, reviewing and optimizing DAX measures, calculated columns and calculated tables so results are correct, readable, reusable and fast. **Optimization must never change business results.**

## Config source

| Topic | JSON path |
|---|---|
| Discouraged functions (`FORMAT`, `ALL`, `REMOVEFILTERS`, `ALLEXCEPT`) | `config/data-format-standards.json` -> `semanticModel.dax.discouragedFunctions` |
| Division rule and pattern | `semanticModel.dax.divisionRule`, `semanticModel.dax.divisionPattern`, `semanticModel.dax.tier` |
| Measure names, descriptions, folders | `semanticModel.naming`, `.descriptions`, `.displayFolders` |
| Format strings and value rules | `formats.*`, `valueRules.missing`, `valueRules.zero`, `metricFormats.*` |
| Preserved objects | `semanticModel.preserve` |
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

The DAX checks are text-pattern checks over the model's DAX. Severity is assigned by the validator script, not by config. `semanticModel.dax.tier` is `recommended`, so SM-010, SM-011 and SM-012 report WARNING unless an approved exception exists.

---

## 1. Rules

| # | Rule | Tier |
|---|---|---|
| 1 | **Meaningful names.** Business-friendly, with spaces, matching `semanticModel.naming.measureNameRegex` (see [06](06-semantic-model.md) section 5.1). | Mandatory |
| 2 | **Explicit measures.** Every value on a visual comes from a named measure, not an implicit column aggregation. | Guidance (not machine-enforced) |
| 3 | **Reusable base measures.** Build derived measures from base measures (`01 - Base Measures`), do not repeat the same expression. Never duplicate an existing measure. | Guidance (not machine-enforced) |
| 4 | **Format through `formatString`**, not `FORMAT()`. `FORMAT` returns text and breaks sorting and aggregation. Allowed only when a text label is the intended output. | Recommended default (SM-010) |
| 5 | **Use `DIVIDE()`** instead of `/` when the denominator is a measure, column or expression. | Recommended default (SM-012) |
| 6 | **Do not use `ALL()`, `REMOVEFILTERS()` or `ALLEXCEPT()` without understanding the impact** on project-level and other report filter contexts. If you keep one, document it in the description (`Filters:` line) and, for the validator, use an approved exception. | Recommended default (SM-011) |
| 7 | **Document** each measure (purpose, logic, filters, unit, dependencies, assumptions). | Mandatory (SM-002 to SM-004) |
| 8 | **Blank handling.** Do not turn BLANK into 0 until you understand the business meaning. Zero is shown as a real zero. | Mandatory (`valueRules.zero`, `valueRules.missing`) |
| 9 | **Indentation and readability.** One argument per line for long calls; consistent spacing; operators at line starts; run DAX Formatter conventions. | Guidance (not machine-enforced) |
| 10 | **`VAR` / `RETURN`** for any sub-expression used more than once or to name a step. | Guidance (not machine-enforced) |
| 11 | **Avoid calculated columns and tables** when a measure works. | Guidance (not machine-enforced) |
| 12 | **Preserve business results.** Optimization rewrites must be result-preserving and verified against the original on the same filter contexts. | Mandatory (`semanticModel.preserve`: "existing business logic") |
| 13 | Test measures with project filters, the date slicer, and each security role. | Requires manual verification |

### Discouraged functions

From `semanticModel.dax.discouragedFunctions` (patterns are regular expressions):

| Check | Pattern | Why |
|---|---|---|
| SM-010 | `\bFORMAT\s*\(` | Converts a number to text. Use `formatString` or a dynamic format string unless a text label is the intended output. |
| SM-011 | `\bALL\s*\(` | Removes filters, including project-level and other report filters. |
| SM-011 | `\bREMOVEFILTERS\s*\(` | Same as above. |
| SM-011 | `\bALLEXCEPT\s*\(` | Removes filters on all but the listed columns. |

Division: `divisionRule` = "Use DIVIDE() instead of the / operator for division with a variable denominator." Pattern: `[\]\)]\s*/\s*[\[\(A-Za-z']` (SM-012). Division by a literal constant such as `[Total] / 1000` does not match the pattern.

Pattern limits: these are text matches. `ALLSELECTED(` and `ALLNOBLANKROW(` do not match `\bALL\s*\(`. A match inside a comment or string literal is still reported.

## 2. Context

| Concept | Standard |
|---|---|
| Row context | Created by calculated columns and iterators (`SUMX`, `AVERAGEX`, `FILTER`). Inside a measure, row context does not filter other tables until context transition. |
| Filter context | Created by slicers, visuals, report/page/visual filters, RLS and `CALCULATE`. Measures always evaluate in filter context. |
| `CALCULATE` | The only function that changes filter context. Know that a boolean predicate such as `Table[Col] = "X"` **replaces** existing filters on that column; use `KEEPFILTERS` to intersect with them. |
| Context transition | A measure referenced inside an iterator becomes `CALCULATE`. Use it deliberately and watch cost on high-cardinality iteration. |

All guidance in this table: Guidance (not machine-enforced).

## 3. Patterns

### 3.1 Safe division

```dax
Budget Consumed % =
DIVIDE ( [Total Actual Cost], [Total Budget] )
```

`DIVIDE` returns BLANK for a zero or blank denominator. Rewriting `[A] / [B]` to `DIVIDE ( [A], [B] )` is result-preserving everywhere except where the denominator is zero (the `/` operator returns infinity or NaN). Treat that as an intentional correction and confirm it with the metric owner.

### 3.2 VAR / RETURN

```dax
Budget Overrun =
VAR _actual = [Total Actual Cost]
VAR _budget = [Total Budget]
RETURN
    IF ( _actual > _budget, _actual - _budget, 0 )
```

Variables are evaluated once, in the filter context where they are defined. This is result-preserving when the rewritten expression is evaluated in the same context.

### 3.3 Time intelligence

```dax
Actual Cost YTD =
TOTALYTD ( [Total Actual Cost], 'Dim Date'[Date] )

Actual Cost Prior Year =
CALCULATE ( [Total Actual Cost], SAMEPERIODLASTYEAR ( 'Dim Date'[Date] ) )
```

Requires the marked date table with `dataCategory: Time` ([06](06-semantic-model.md) section 2). Put these in `05 - Time Intelligence`. Use the fiscal year-end argument when reports are fiscal. Do not rely on auto date/time tables.

### 3.4 Variance

Use the `variance` format (`#,##0.0;-#,##0.0;0.0`, `metricFormats.variance`). Return the numeric variance from one measure and the favorable/unfavorable status from a separate measure, because sign does not imply good or bad (`design-tokens.json` `colors.statusMeaning`).

## 4. Before / after (result-preserving)

| # | Before | After | Why the result is identical |
|---|---|---|---|
| 1 | `SUMX ( 'Fact Cost', 'Fact Cost'[Actual Cost] )` | `SUM ( 'Fact Cost'[Actual Cost] )` | An iterator over a single column with no expression is the same sum; `SUM` is cheaper. |
| 2 | `IF ( [Total Actual Cost] > [Total Budget], [Total Actual Cost] - [Total Budget], 0 )` | `VAR` version in 3.2 | Same measures, same context; each is evaluated once. |
| 3 | `IF ( ISBLANK ( [Open Items] ), 0, [Open Items] )` | `COALESCE ( [Open Items], 0 )` | Same logic. Whether to convert BLANK to 0 at all is a business decision (`valueRules.missing`); do not add it during optimization. |
| 4 | `CALCULATE ( [Total Actual Cost], FILTER ( 'Fact Cost', 'Fact Cost'[Status] = "Open" ) )` | `CALCULATE ( [Total Actual Cost], KEEPFILTERS ( 'Fact Cost'[Status] = "Open" ) )` | `FILTER` over the table respects existing filters on Status. The plain boolean `'Fact Cost'[Status] = "Open"` would replace them and is **not** equivalent, so use `KEEPFILTERS`. |
| 5 | `[Total Actual Cost] / [Total Budget]` | `DIVIDE ( [Total Actual Cost], [Total Budget] )` | Equal for non-zero denominators; differs at zero (see 3.1). Confirm before applying. |

Always compare the before and after measure on the same visuals with project filters, a date slicer and each security role applied, and keep the comparison as evidence.

## 5. Performance

See [09 - Performance](09-performance.md). In DAX specifically:

| Rule | Tier |
|---|---|
| Prefer column predicates in `CALCULATE` over `FILTER` of a whole table where equivalence holds (see before/after #4). | Guidance (not machine-enforced) |
| Avoid iterating large fact tables with row-by-row logic that an aggregation can express. | Guidance (not machine-enforced) |
| Avoid calculated columns on large facts; push logic to the source or Power Query where appropriate. | Guidance (not machine-enforced) |
| Measure speed in Performance Analyzer or DAX Studio before and after. | Requires manual verification |

## 6. Existing skills that help

| Skill | Use |
|---|---|
| `powerbi-modeling` (user skill) | Inspect the live model, create measures, relationships and documentation through the Power BI modeling tools. |
| `power-bi-dax-optimization` (user skill) | Structured DAX performance and readability review. Apply the result-preserving rule above. |
| Fabric `semantic-model-authoring` skill | Authoring and deploying semantic model changes in Fabric. |

See [docs/fabric-skills-integration.md](../docs/fabric-skills-integration.md) for how these are used with this repository. Skill output does not override the config; the config wins.

## Validation

| Check ID | Area | Tier |
|---|---|---|
| SM-010 | `FORMAT()` used on a numeric value | Recommended default |
| SM-011 | Discouraged filter functions (`ALL`, `REMOVEFILTERS`, `ALLEXCEPT`) | Recommended default |
| SM-012 | `DIVIDE()` instead of `/` | Recommended default |
| SM-001 to SM-006 | Names, descriptions, folders, format strings (see [06](06-semantic-model.md)) | Mandatory |

**Requires manual verification:** business correctness of any measure, equivalence after optimization, behavior under security roles, whether a removed filter is intended.

## Do not

- Do not use `ALL()`, `REMOVEFILTERS()` or `ALLEXCEPT()` without confirming what filters they remove, including project-level and other report filters.
- Do not use `FORMAT()` to format a numeric measure.
- Do not use `/` with a variable denominator.
- Do not convert BLANK to 0 without understanding the business meaning.
- Do not create a measure that duplicates an existing one.
- Do not change a measure's results while "optimizing".
- Do not add a calculated column or table when a measure is enough.
- Do not rely on measures with no description.
