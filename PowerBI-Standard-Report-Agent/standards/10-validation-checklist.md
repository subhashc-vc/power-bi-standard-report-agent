# 10 - Validation Checklist

## Purpose

The complete list of checks, how results are reported, how the compliance score is calculated, and how exceptions and inherited theme settings are handled. Use it as the sign-off checklist before a report or semantic model is delivered.

## Config source

| Topic | JSON path |
|---|---|
| Statuses, severities, weights, score formula, thresholds | `config/design-tokens.json` -> `validation.*` |
| Tier definitions | `design-tokens.json` -> `enforcementTiers` |
| Canvas, layout, surfaces, typography, colors, accessibility, performance | `design-tokens.json` -> `canvas`, `layout`, `surfaces`, `typography`, `colors`, `accessibility`, `performance` |
| Formatting rule IDs, severities, expected values | `config/visual-standards.json` -> `formattingRules[]` |
| Size variants, visual-type minimums, unsupported targets, interaction | `visual-standards.json` -> `sizeVariants`, `visualTypes`, `unsupportedNativeTargets`, `interaction` |
| Pinned PBIR schema versions | `visual-standards.json` -> `pbirSchemas` |
| Semantic model rules | `config/data-format-standards.json` -> `semanticModel.*` |
| Approved exceptions | `config/approved-exceptions.json` |

## Enforcement legend

| Tier label | `enforcementTiers` key | Validator outcome |
|---|---|---|
| **Mandatory** | `mandatory` | FAIL |
| **Recommended default** | `recommended` | WARNING unless an approved exception exists |
| **Allowed exception** | `allowedException` | Acceptable when listed in `config/approved-exceptions.json` |
| **Unsupported native property** | `unsupportedNative` | Design target; cannot be enforced through a native property |
| **Requires manual verification** | `manualVerification` | NOT VERIFIED until a person confirms |
| **Guidance (not machine-enforced)** | n/a | Advice not present in config; reviewed by people only |

---

## 1. Statuses and severities

Statuses (`validation.statuses`):

| Status | Meaning |
|---|---|
| PASS | The actual value meets the expected value. |
| FAIL | A Mandatory rule is not met. |
| WARNING | A Recommended default is not met and no approved exception exists. |
| NOT VERIFIED | The check cannot be resolved from the files (manual verification, or an inherited value that could not be resolved). Never counts as PASS. |
| NOT APPLICABLE | The rule does not apply to the object (for example `CARD-*` rules on a table). |

Severities (`validation.severities`) and weights (`validation.severityWeights`):

| Severity | Weight |
|---|---|
| critical | 5 |
| major | 3 |
| minor | 1 |
| info | 0 |

`validation.criticalFailBlocksDelivery` is `true`: a FAIL with severity critical blocks delivery. For the typography and format `formattingRules`, severity comes from `visual-standards.json`. For other checks, severity is assigned by the validation scripts; config does not set it.

## 2. Result fields

Every result row carries:

| Field | Content |
|---|---|
| Check ID | For example `VZ-003`, `CARD-VALUE-SIZE`, `SM-001` |
| Report page | Page display name and folder, or blank for model checks |
| Visual or model object name | Visual id (and title when present), or table/measure/column name |
| Property | The property checked, for example `visualContainerObjects.title.fontSize` |
| Expected value | From config (quote the JSON path in the message where useful) |
| Actual value | What the file contains, or `inherited from theme: <value>`, or `unresolved` |
| Validation status | One of the five statuses |
| Severity | critical, major, minor or info |
| File location | Path to the `visual.json`, `page.json`, `report.json`, `.tmdl` or other file (and line if known) |
| Recommended correction | The change that would make the check pass |

## 3. Compliance score

From `validation.scoreFormula`:

```
score = sum(weight of PASS + warningCredit * weight of WARNING)
        / sum(weight of PASS + FAIL + WARNING) * 100
coverage = verified / (verified + NOT VERIFIED) * 100
```

| Parameter | Value | Path |
|---|---|---|
| `warningCredit` | 0.5 | `validation.warningCredit` |
| Pass threshold | 90 percent | `validation.passThresholdPercent` |
| Minimum coverage | 70 percent | `validation.minimumCoveragePercent` |
| Critical FAIL blocks delivery | true | `validation.criticalFailBlocksDelivery` |

Rules:

- NOT VERIFIED and NOT APPLICABLE checks are **excluded from the score** and reported separately.
- `info` checks have weight 0, so they never change the score; they still appear in the report.
- "verified" in the coverage formula is read as the checks with status PASS, FAIL or WARNING. NOT APPLICABLE checks are in neither term.
- Delivery readiness (Guidance, not machine-enforced): score at least 90, coverage at least 70, and no critical FAIL. If the score denominator is 0, report the score as "not calculable" rather than 100.

**Worked example.** Six PASS major checks (6 x 3 = 18), one WARNING major (weight 3), one FAIL minor (weight 1), two NOT VERIFIED:

- numerator = 18 + 0.5 x 3 = 19.5; denominator = 18 + 3 + 1 = 22; **score = 88.6** (below 90).
- verified = 8; coverage = 8 / (8 + 2) x 100 = **80** (meets 70).

## 4. Coverage reporting

The compliance report states, for each run: score, coverage, counts by status, counts by severity, the list of NOT VERIFIED checks with the reason (manual or unresolved), and the list of applied exceptions. A high score with low coverage is not a pass: coverage below 70 percent means too much is unverified.

## 5. Approved exceptions

File: `config/approved-exceptions.json`. Each record has the fields:

| Field | Content |
|---|---|
| `checkId` | The check being excepted (for example `VZ-006`) |
| `page` | Report page (or the model) the exception applies to |
| `object` | Visual or model object name |
| `reason` | Business or technical reason |
| `approvedBy` | Approver |
| `approvedOn` | Approval date |
| `expires` | Expiry date |

Handling:

- An exception matches only on `checkId` + `page` + `object`. Broad matches are not permitted.
- An expired record (`expires` in the past) is ignored and the original status applies.
- Exceptions are valid for **Recommended default** and **Allowed exception** tiers. Config defines one exception path on a Mandatory rule: any page size other than the standard needs an approved exception (`canvas.specialPurposePages.approvedSpecial`). Any other exception on a Mandatory check needs governance approval.
- Expected treatment (verify in the script): an excepted result is reported as PASS with a note that an exception was applied, and all applied exceptions are listed in the compliance report. Config does not state how exceptions score.

## 6. Inherited theme settings

A property that is absent from a visual's `visual.json` is inherited from the registered theme (`TH-001`).

| Situation | Result |
|---|---|
| The visual sets the property | Compare the visual value to the expected value. |
| The visual does not set it and the theme sets it | Compare the theme value. Actual value shows `inherited from theme: <value>`. |
| The visual does not set it and the value cannot be resolved (theme missing, theme not registered, property not in the theme) | **NOT VERIFIED**. Never PASS. |
| The rule has `absentMeansPass: true` (`CHART-VALAXIS-START`) | PASS when absent, because the automatic axis starts at zero for bar and column charts. |

## 7. How to run

```
python scripts/validate-report.py <path>
python scripts/validate-semantic-model.py <path>
python scripts/generate-compliance-report.py --inputs a.json b.json --out-dir validation-results
```

- `<path>` is the report (PBIR) or semantic model (TMDL) location the script accepts; see each script's `--help` for the exact forms.
- `generate-compliance-report.py` merges the JSON outputs of the two validators into the score and coverage report in `validation-results/`.
- **SC-001** is not a repository script. Run `powerbi-report-author validate` on the report; the pinned schema versions are in `visual-standards.json` `pbirSchemas` (`visualContainer` 2.9.0, `page` 2.1.0, `report` 3.3.0) and the CLI output is authoritative.

## 8. Checklist

Tick each item with a status. Tiers apply as in the legend.

### 8.1 Page (PG)

| Done | ID | Check | Config | Tier |
|---|---|---|---|---|
| [ ] | PG-001 | Canvas width is 1920 | `canvas.width` | Mandatory |
| [ ] | PG-002 | Canvas height is 1080 | `canvas.height` | Mandatory |
| [ ] | PG-003 | Display option is `FitToPage` | `canvas.pbirDisplayOption`, `pbirDisplayOptionTier` | Recommended default |
| [ ] | PG-004 | Page background is `#F5F6F8` | `surfaces.pageBackground` | Mandatory |

Tooltip (320 x 240; maximum 480 x 360) and mobile pages are exempt from the 1920 x 1080 rule (`canvas.specialPurposePages`). Any other page size needs an approved exception.

### 8.2 Layout (VZ)

| Done | ID | Check | Config | Tier |
|---|---|---|---|---|
| [ ] | VZ-001 | Visual is inside the canvas | `canvas.width`, `canvas.height` | Mandatory |
| [ ] | VZ-002 | Visual is inside margins and zones | `layout.outerMargin` (24), `layout.zones`, `layout.derived`; header and footer may be full bleed (`fullBleedAllowed`) | Mandatory (`layout.tier`) |
| [ ] | VZ-003 | No overlap, except shape, basicShape, image, textbox | `groups.overlapAllowedTypes` | Mandatory (`layout.tier`) |
| [ ] | VZ-004 | Grid alignment, 12 columns, snap tolerance 1.5 | `layout.gridColumns`, `layout.gridSnapTolerance` | Mandatory (`layout.tier`); tolerance Recommended default (`layout.tolerancesTier`) |
| [ ] | VZ-005 | Horizontal and vertical spacing 16, tolerance 1.0 | `layout.horizontalSpacing`, `verticalSpacing`, `spacingTolerance` | Mandatory (`layout.tier`); tolerance Recommended default |
| [ ] | VZ-006 | Visual meets the type minimum size | `visualTypes.*.min` | Recommended default (dimensions are design targets) |
| [ ] | VZ-007 | KPI cards in a row have equal height | `sizeVariants.kpiCard.equalHeightWithinRow` | Mandatory |
| [ ] | VZ-008 | Slicer matches a size variant | `sizeVariants.slicer` | Recommended default |

Not machine-enforced: internal visual padding of 16 (`unsupportedNativeTargets`, Requires manual verification); bar corner radius and bar occupancy (Unsupported native property).

### 8.3 Typography and visual format rules

Rule IDs come from `visual-standards.json` `formattingRules`. "Container" rules read `visualContainerObjects`; the rest read `objects`. Expected values are resolved from the `expectedRef` path.

| ID | Applies to | Object.property | Expected (config path) | Severity | Tier |
|---|---|---|---|---|---|
| VC-TITLE-FONT-SIZE | dataVisuals | title.fontSize | 18 (`typography.components.visualTitle.size`) | major | Mandatory |
| VC-TITLE-FONT-FAMILY | dataVisuals | title.fontFamily | `typography.allowedFontFamilies` | major | Mandatory |
| VC-SUBTITLE-FONT-SIZE | dataVisuals | subTitle.fontSize | 14 (`typography.components.visualSubtitle.size`) | minor | Mandatory |
| VC-BORDER-RADIUS | dataVisuals | border.radius | 8 (`surfaces.visualCornerRadius`) | minor | Mandatory |
| VC-BORDER-WIDTH | dataVisuals | border.width | 1 (`surfaces.visualBorderWidth`) | minor | Mandatory |
| VC-BORDER-COLOR | dataVisuals | border.color | `#E2E5E9` (`surfaces.visualBorderColor`) | minor | Mandatory |
| VC-BACKGROUND-COLOR | dataVisuals | background.color | `#FFFFFF` (`surfaces.visualBackground`) | minor | Mandatory |
| VC-SHADOW-OFF | dataVisuals | dropShadow.show | false | minor | Mandatory |
| CARD-VALUE-SIZE | cardVisual | value.fontSize | 36 to 44, default 40 (`kpiCalloutValue.minSize`, `maxSize`, `size`) | major | Mandatory |
| CARD-VALUE-FONT | cardVisual | value.fontFamily | `typography.allowedFontFamilies` | major | Mandatory |
| CARD-LABEL-SIZE | cardVisual | label.fontSize | 16 (`kpiCategoryLabel.size`) | major | Mandatory |
| CARD-REFLABEL-VALUE-SIZE | cardVisual | referenceLabelValue.valueFontSize | 13 (`kpiReferenceLabel.size`) | minor | Mandatory |
| CARD-REFLABEL-TITLE-SIZE | cardVisual | referenceLabelTitle.titleFontSize | 13 (`kpiReferenceLabel.size`) | minor | Mandatory |
| CARD-REFLABEL-DETAIL-SIZE | cardVisual | referenceLabelDetail.detailFontSize | 13 (`kpiReferenceLabel.size`) | minor | Mandatory |
| SLICER-HEADER-SIZE | slicer | header.textSize | 14 (`slicerTitle.size`) | major | Mandatory |
| SLICER-HEADER-FONT | slicer | header.fontFamily | allowed families | major | Mandatory |
| SLICER-ITEMS-SIZE | slicer | items.textSize | 14 (`slicerValues.size`) | major | Mandatory |
| SLICER-ITEMS-FONT | slicer | items.fontFamily | allowed families | major | Mandatory |
| CHART-CATAXIS-LABEL-SIZE | cartesianCharts | categoryAxis.fontSize | 13 (`xAxisLabels.size`) | major | Mandatory |
| CHART-CATAXIS-TITLE-SIZE | cartesianCharts | categoryAxis.titleFontSize | 14 (`xAxisTitle.size`) | minor | Mandatory |
| CHART-VALAXIS-LABEL-SIZE | cartesianCharts | valueAxis.fontSize | 13 (`yAxisLabels.size`) | major | Mandatory |
| CHART-VALAXIS-TITLE-SIZE | cartesianCharts | valueAxis.titleFontSize | 14 (`yAxisTitle.size`) | minor | Mandatory |
| CHART-DATALABEL-SIZE | dataLabelTypes | labels.fontSize | 13 (`dataLabels.size`) | major | Mandatory |
| CHART-LEGEND-SIZE | cartesianCharts | legend.fontSize | 13 (`legendValues.size`) | major | Mandatory |
| CHART-VALAXIS-GRIDLINE-COLOR | cartesianCharts | valueAxis.gridlineColor | `#E2E5E9` (`colors.border`) | minor | Mandatory |
| CHART-CATAXIS-INNER-PADDING | barColumnCharts | categoryAxis.innerPadding | 25 | info | Recommended default |
| CHART-VALAXIS-START | barColumnCharts | valueAxis.start | 0 (absent means PASS) | major | Mandatory |
| CHART-LEGEND-POSITION | cartesianCharts | legend.position | Top, TopCenter or TopRight | info | Recommended default |
| TABLE-HEADER-SIZE | tableEx | columnHeaders.fontSize | 14 (`tableHeaders.size`) | major | Mandatory |
| TABLE-HEADER-BACK | tableEx, pivotTable | columnHeaders.backColor | `#E9EEF3` (`colors.tableHeaderBackground`) | minor | Mandatory |
| TABLE-VALUES-SIZE | tableEx | values.fontSize | 13 (`tableValues.size`) | major | Mandatory |
| TABLE-TOTAL-SIZE | tableEx | total.fontSize | 14 (`tableMatrixTotals.size`) | major | Mandatory |
| TABLE-ALT-ROW | tableEx, pivotTable | values.backColorSecondary | `#F5F6F8` (`colors.tableAlternateRowBackground`) | minor | Mandatory |
| TABLE-GRID-VERTICAL-OFF | tableEx, pivotTable | grid.gridVertical | false | minor | Mandatory |
| TABLE-GRID-HORIZONTAL-COLOR | tableEx, pivotTable | grid.gridHorizontalColor | `#E2E5E9` (`colors.border`) | minor | Mandatory |
| TABLE-ROW-PADDING | tableEx, pivotTable | grid.rowPadding | 8 | info | Recommended default |
| MATRIX-ROWHEADER-SIZE | pivotTable | rowHeaders.fontSize | 14 (`matrixRowHeaders.size`) | major | Mandatory |
| MATRIX-COLHEADER-SIZE | pivotTable | columnHeaders.fontSize | 14 (`matrixColumnHeaders.size`) | major | Mandatory |
| MATRIX-VALUES-SIZE | pivotTable | values.fontSize | 13 (`matrixValues.size`) | major | Mandatory |
| MATRIX-TOTAL-SIZE | pivotTable | total.fontSize | 14 (`tableMatrixTotals.size`) | major | Mandatory |

The `appliesTo` groups are defined in `visual-standards.json` `groups`. Rules apply to visual types in the group; other visual types report NOT APPLICABLE.

### 8.4 Color, accessibility, theme, performance, schema

| Done | ID | Check | Config | Tier |
|---|---|---|---|---|
| [ ] | CL-001 | Colors used are in the approved palette (core, status, categorical, sequential, diverging, states, approved neutral tints) | `colors.*`, `colors.approvedNeutralTints` | Mandatory (`colors.tier`) |
| [ ] | CL-002 | Text contrast: 4.5, or 3.0 for text of 18 pt or larger, on the default visual background | `accessibility.minimumTextContrastRatio`, `minimumLargeTextContrastRatio`, `largeTextMinimumPoints` | Mandatory |
| [ ] | AC-001 | Alt text on data visuals | `accessibility.requireAltTextOnDataVisuals` | Mandatory |
| [ ] | AC-002 | Visual title present on data visuals | `accessibility.requireVisualTitles` | Mandatory |
| [ ] | TH-001 | Enterprise theme is registered in the report | `tokenSet.paletteOverride` (theme file and tokens stay in sync) | Tier and severity set by script; config gives no tier |
| [ ] | PF-001 | Visuals per page: target 15, upper 25 | `performance.*` | Recommended default |
| [ ] | SC-001 | PBIR schema validation through `powerbi-report-author` | `visual-standards.json` `pbirSchemas` | Tier set by script; config gives no tier |

### 8.5 Semantic model (SM)

| Done | ID | Check | Config | Tier |
|---|---|---|---|---|
| [ ] | SM-001 | Measure name | `semanticModel.naming` | Mandatory |
| [ ] | SM-002 | Measure description (at least 20 characters) | `semanticModel.descriptions` | Mandatory |
| [ ] | SM-003 | Calculated column description | `semanticModel.descriptions` | Mandatory |
| [ ] | SM-004 | Calculated table description | `semanticModel.descriptions` | Mandatory |
| [ ] | SM-005 | Display folder present and matching the regex | `semanticModel.displayFolders` | Mandatory |
| [ ] | SM-006 | Format string on numeric measures and date columns | `semanticModel.formatStrings` | Mandatory |
| [ ] | SM-007 | Data type (identifiers are string) | `semanticModel.dataTypes` | Recommended default |
| [ ] | SM-008 | Field reference | `semanticModel.preserve` ("report bindings") | Tier and severity set by script; config gives no tier |
| [ ] | SM-009 | Hidden technical field | `semanticModel.hiddenTechnicalColumns` | Recommended default |
| [ ] | SM-010 | No DAX `FORMAT()` on numeric values | `semanticModel.dax.discouragedFunctions` | Recommended default |
| [ ] | SM-011 | Discouraged filter functions `ALL`, `REMOVEFILTERS`, `ALLEXCEPT` | `semanticModel.dax.discouragedFunctions` | Recommended default |
| [ ] | SM-012 | `DIVIDE()` instead of `/` | `semanticModel.dax.divisionRule`, `divisionPattern` | Recommended default |
| [ ] | SM-013 | Summarization of keys and IDs is none | `semanticModel.summarization` | Recommended default |
| [ ] | SM-014 | Marked date table, `dataCategory` Time | `semanticModel.dateTable` | Recommended default |
| [ ] | SM-015 | Relationships: single-direction preferred, both-direction approved | `semanticModel.relationships` | Recommended default |

Details: [06](06-semantic-model.md), [07](07-dax-standards.md). Layout and formats: standards 01 to 05 in this folder.

## 9. Always Requires manual verification

These cannot be established from PBIR or TMDL files. They are reported as NOT VERIFIED until a person records a confirmation.

| Item | Why | Config |
|---|---|---|
| Tab order and keyboard flow | Reading order is a judgement; `position.tabOrder` can be read but not judged | `accessibility.tierNotes` |
| Screen-reader behavior | Needs assistive technology | `accessibility.tierNotes` |
| Hover states | Not exposed uniformly | `colors.states.hoverTier`, `unsupportedNativeTargets` |
| Font weight rendering (Semibold, Bold) | Depends on font family name and bold toggle per visual | `typography.weightMapping.tier`, `unsupportedNativeTargets` |
| Resolution fit (1920 x 1080, 1600 x 900, 1366 x 768) | Needs viewing at each size | `accessibility.requiredLaptopResolutions`, `tierNotes` |
| Internal visual padding of 16 | Visuals add their own padding | `unsupportedNativeTargets` |
| Visual interactions semantics (edit-interactions matrix is correct for the business) | Only the business can confirm | `interaction.*`; see [11](11-navigation-and-interactions.md) |
| Reset-filters bookmark behavior | Needs "Data" captured in the bookmark | [11](11-navigation-and-interactions.md) |
| Business correctness of numbers and definitions | Needs source comparison | [06](06-semantic-model.md) |
| Non-text contrast, alt-text quality, status not relying on color alone | Needs review | [08](08-accessibility.md) |
| Security role behavior (RLS/OLS) | Needs testing per role | [06](06-semantic-model.md) |

## Do not

- Do not mark a check PASS when the value is inherited and cannot be resolved; use NOT VERIFIED.
- Do not count NOT VERIFIED or NOT APPLICABLE checks in the score.
- Do not deliver with a critical FAIL.
- Do not hide low coverage behind a high score.
- Do not add exceptions without `approvedBy`, `approvedOn` and `expires`.
- Do not edit config values to make a check pass; change the config centrally with approval.
- Do not infer business correctness from a passing compliance score.
