# 02 - Typography Standards

## Purpose

Fixes one typeface and one size scale so text is legible, hierarchical and identical across reports. This document explains the values in the config and shows which PBIR property carries each size. It never redefines them; if a number here disagrees with the JSON, the JSON wins.

## Config source

| Topic | JSON path |
|---|---|
| Font family and allowed families | `config/design-tokens.json` -> `typography.fontFamily`, `typography.allowedFontFamilies` |
| Component sizes, weights, color roles | `typography.components.*` |
| Weight mapping | `typography.weightMapping.*` |
| Minimum font size | `typography.minimumFontSizeAnyText` |
| Alignment and word wrap | `typography.alignment.*`, `typography.wordWrap.*` |
| Text colors (color roles) | `colors.textPrimary`, `colors.textSecondary`, `colors.textOnDark`, `colors.textDisabled` |
| Contrast thresholds | `accessibility.*` |
| PBIR property names and rule IDs | `config/visual-standards.json` -> `formattingRules[]`, `unsupportedNativeTargets` |
| Tier names | `enforcementTiers` |

## Enforcement legend

| Tier label | `enforcementTiers` key | Validator outcome |
|---|---|---|
| **Mandatory** | `mandatory` | FAIL |
| **Recommended default** | `recommended` | WARNING unless an approved exception exists |
| **Allowed exception** | `allowedException` | Acceptable when listed in `config/approved-exceptions.json` |
| **Unsupported native property** | `unsupportedNative` | Design target; cannot be enforced through a native property |
| **Requires manual verification** | `manualVerification` | NOT VERIFIED until a person confirms |
| **Guidance (not machine-enforced)** | n/a | Advice not present in config; reviewed by people only |

`typography.tier` is `mandatory`. `typography.alignmentTier` is `recommended`. `typography.weightMapping.tier` is `manualVerification`. Font sizes are Power BI font points.

---

## 1. Typeface

| Rule | Config path | Value | Tier |
|---|---|---|---|
| Font family | `typography.fontFamily` | Segoe UI | Mandatory |
| Allowed families in PBIR | `typography.allowedFontFamilies` | `Segoe UI`, `Segoe UI Semibold`, `Segoe UI Bold` | Mandatory |
| Smallest text anywhere | `typography.minimumFontSizeAnyText` | 11 | Mandatory |

No other typeface may be used, including in text boxes, buttons, tooltips and custom visuals where a font family can be set.

## 2. Component scale

All components come from `typography.components`. Colors are the color roles in section 5.

| Component (`typography.components.<key>`) | Size (pt) | Weight | Color role |
|---|---|---|---|
| `reportTitle` | 32 | Bold | `textPrimary` |
| `pageTitle` | 26 | Semibold | `textPrimary` |
| `sectionHeading` | 22 | Semibold | `textPrimary` |
| `visualTitle` | 18 | Semibold | `textPrimary` |
| `visualSubtitle` | 14 | Regular | `textSecondary` |
| `kpiCalloutValue` | 40 (range 36 to 44) | Semibold | `textPrimary` |
| `kpiCategoryLabel` | 16 | Regular | `textSecondary` |
| `kpiReferenceLabel` | 13 | Regular | `textSecondary` |
| `slicerTitle` | 14 | Semibold | `textPrimary` |
| `slicerValues` | 14 | Regular | `textPrimary` |
| `xAxisTitle` | 14 | Semibold | `textSecondary` |
| `yAxisTitle` | 14 | Semibold | `textSecondary` |
| `xAxisLabels` | 13 | Regular | `textSecondary` |
| `yAxisLabels` | 13 | Regular | `textSecondary` |
| `dataLabels` | 13 | Regular | `textPrimary` |
| `legendTitle` | 14 | Semibold | `textSecondary` |
| `legendValues` | 13 | Regular | `textSecondary` |
| `tableHeaders` | 14 | Semibold | `textPrimary` |
| `tableValues` | 13 | Regular | `textPrimary` |
| `matrixRowHeaders` | 14 | Semibold | `textPrimary` |
| `matrixColumnHeaders` | 14 | Semibold | `textPrimary` |
| `matrixValues` | 13 | Regular | `textPrimary` |
| `tableMatrixTotals` | 14 | Bold | `textPrimary` |
| `tooltipTitle` | 16 | Semibold | `textPrimary` |
| `tooltipValues` | 13 | Regular | `textPrimary` |
| `navigationButtons` | 14 | Semibold | `textPrimary` |
| `footer` | 11 | Regular | `textSecondary` |
| `lastRefresh` | 11 | Regular | `textSecondary` |

`kpiCalloutValue` carries `minSize` 36, `maxSize` 44 and default `size` 40. Sizes and weights are Mandatory (`typography.tier`).

## 3. Hierarchy

Size, weight and color together express importance. From most to least prominent:

| Level | Components | Role |
|---|---|---|
| 1 | `kpiCalloutValue` (40), `reportTitle` (32) | The number or name the reader should see first |
| 2 | `pageTitle` (26), `sectionHeading` (22) | Page and section identity |
| 3 | `visualTitle` (18), `kpiCategoryLabel` (16), `tooltipTitle` (16) | What a visual or KPI shows |
| 4 | 14 pt: subtitles, slicer text, axis titles, legend title, headers, totals, navigation | Supporting structure |
| 5 | 13 pt: axis labels, data labels, legend values, table and matrix values, reference labels, tooltip values | Data detail |
| 6 | 11 pt: footer, last refresh | Metadata |

Rules (Guidance (not machine-enforced) unless noted):

- Use only sizes from the scale; do not add intermediate sizes.
- Emphasize with weight and color role before size. Do not use italic or underline for emphasis; neither is part of the scale.
- A visual title must always be larger than its subtitle and its data text (18 > 14 > 13), which `typography.components` already guarantees.
- Totals use Bold (14) so they stay distinguishable from 13 pt Regular values.

## 4. Weights and PBIR mapping

`typography.weightMapping` maps each weight to a family name and bold toggle.

| Weight | PBIR font family | Bold toggle |
|---|---|---|
| Regular | `Segoe UI` | false |
| Semibold | `Segoe UI Semibold` | false |
| Bold | `Segoe UI` | true |

Tier: Requires manual verification (`typography.weightMapping.tier`). Power BI exposes weight through the family name and the bold toggle, and the options differ per visual. The validator can confirm the family is in `allowedFontFamilies` but cannot prove that Semibold or Bold renders as intended. A person confirms the rendering in Desktop.

Set the weight with the object's own properties (for example `fontFamily` plus `bold`, or `titleFontFamily` plus `titleBold` for axis titles); do not rely on theme defaults alone.

## 5. Color roles

| Color role | Config path | Hex | Contrast on `#FFFFFF` (calculated) | Contrast on `#F5F6F8` (calculated) |
|---|---|---|---|---|
| `textPrimary` | `colors.textPrimary` | `#18354C` | 12.71:1 | 11.75:1 |
| `textSecondary` | `colors.textSecondary` | `#475569` | 7.58:1 | 7.01:1 |
| `textOnDark` | `colors.textOnDark` | `#FFFFFF` | on `#18354C`: 12.71:1 | n/a |
| `textDisabled` | `colors.textDisabled` | `#9CA3AF` | 2.54:1 | 2.35:1 |

The contrast columns are calculated WCAG ratios for information only; the thresholds are in `accessibility.*` (`minimumTextContrastRatio` 4.5, `minimumLargeTextContrastRatio` 3.0 for text of at least `largeTextMinimumPoints` 18).

- Use `textPrimary` for titles, values and anything the reader must read. Use `textSecondary` for supporting text (subtitles, axis text, legends, footer).
- `textDisabled` (`#9CA3AF`) is below 4.5:1 on white. Use it only for disabled controls and "Not available" markers, never for essential text (Mandatory; checked by CL-002 where the validator can resolve the background).
- Use `textOnDark` only on selected or dark fills (`colors.states.selected`).
- Text color is set with each object's color property (for example `fontColor`, `labelColor`, `color`, `titleColor`). Colors must come from the approved palette (CL-001); see [03-color-palette.md](03-color-palette.md).

## 6. Alignment

| Content | Alignment | Config path | Tier |
|---|---|---|---|
| Text | Left | `typography.alignment.text` | Recommended default |
| Numeric values | Right | `typography.alignment.numeric` | Recommended default |
| KPI card content | Left | `typography.alignment.kpiDefault` | Recommended default |
| Dates | Left | `typography.alignment.date` | Recommended default |

PBIR properties (verified with `powerbi-report-author formatting describe-object`): `visualContainerObjects.title.alignment`, `visualContainerObjects.subTitle.alignment`, `objects.value.horizontalAlignment` and `objects.label.horizontalAlignment` on `cardVisual`, `objects.columnHeaders.alignment` on `tableEx` and `pivotTable`, `objects.rowHeaders.alignment` on `pivotTable`. Numeric column header alignment should match the values (right).

## 7. Word wrap and truncation

| Element | Rule | Config path | PBIR property | Tier |
|---|---|---|---|---|
| Visual titles | Wrap on | `typography.wordWrap.titles` | `visualContainerObjects.title.titleWrap` | Mandatory (`typography.tier`) |
| Table and matrix headers | Wrap on | `typography.wordWrap.tableHeaders` | `columnHeaders.wordWrap` | Mandatory |
| Table and matrix values | Wrap off | `typography.wordWrap.tableValues` | `values.wordWrap` | Mandatory |
| Truncation style | Ellipsis | `typography.wordWrap.truncation` | Native behavior; no property | Requires manual verification |

Guidance (not machine-enforced): shorten titles and headers with business-friendly abbreviations before accepting truncation, and put the full name in a tooltip. Do not widen a column or title by reducing font size.

## 8. Allowed exceptions and what is not an exception

| Situation | Treatment | Tier |
|---|---|---|
| KPI callout value between 36 and 44 pt | Within `kpiCalloutValue.minSize` and `maxSize`; default 40 | Allowed exception (range defined in config); validated by CARD-VALUE-SIZE |
| Custom or third-party visual that exposes no font properties | Record an approved exception; apply the theme default | Allowed exception |
| Any other size, weight or family | Needs an approved exception record | Allowed exception |
| Text smaller than 11 pt | Not permitted | Mandatory |
| Shrinking text to fit an overcrowded visual or page | Not permitted; remove content, widen the span, split the page or use a tooltip or drill-through | Mandatory |

## 9. PBIR properties that carry each size

Scope `visualContainerObjects` and `objects` follow `formattingRules[].scope` in `config/visual-standards.json`. Rule IDs are in `config/visual-standards.json` -> `formattingRules`. Names were verified in the config or with `powerbi-report-author formatting describe-object <pbirVisualType> <object>`.

| Component | PBIR visual type | Size property | Rule ID |
|---|---|---|---|
| `visualTitle` | data visuals | `visualContainerObjects.title.fontSize` (family: `title.fontFamily`) | VC-TITLE-FONT-SIZE, VC-TITLE-FONT-FAMILY |
| `visualSubtitle` | data visuals | `visualContainerObjects.subTitle.fontSize` | VC-SUBTITLE-FONT-SIZE |
| `kpiCalloutValue` | `cardVisual` | `objects.value.fontSize` (family: `value.fontFamily`) | CARD-VALUE-SIZE, CARD-VALUE-FONT |
| `kpiCategoryLabel` | `cardVisual` | `objects.label.fontSize` | CARD-LABEL-SIZE |
| `kpiReferenceLabel` | `cardVisual` | `objects.referenceLabelValue.valueFontSize`, `objects.referenceLabelTitle.titleFontSize`, `objects.referenceLabelDetail.detailFontSize` | CARD-REFLABEL-VALUE-SIZE, CARD-REFLABEL-TITLE-SIZE, CARD-REFLABEL-DETAIL-SIZE |
| `slicerTitle` | `slicer` | `objects.header.textSize` (family: `header.fontFamily`) | SLICER-HEADER-SIZE, SLICER-HEADER-FONT |
| `slicerValues` | `slicer` | `objects.items.textSize` (family: `items.fontFamily`) | SLICER-ITEMS-SIZE, SLICER-ITEMS-FONT |
| `xAxisLabels` | cartesian charts | `objects.categoryAxis.fontSize` | CHART-CATAXIS-LABEL-SIZE |
| `xAxisTitle` | cartesian charts | `objects.categoryAxis.titleFontSize` | CHART-CATAXIS-TITLE-SIZE |
| `yAxisLabels` | cartesian charts | `objects.valueAxis.fontSize` | CHART-VALAXIS-LABEL-SIZE |
| `yAxisTitle` | cartesian charts | `objects.valueAxis.titleFontSize` | CHART-VALAXIS-TITLE-SIZE |
| `dataLabels` | visual types in `groups.dataLabelTypes` | `objects.labels.fontSize` | CHART-DATALABEL-SIZE |
| `legendValues` | cartesian charts | `objects.legend.fontSize` | CHART-LEGEND-SIZE |
| `tableHeaders` | `tableEx` | `objects.columnHeaders.fontSize` | TABLE-HEADER-SIZE |
| `tableValues` | `tableEx` | `objects.values.fontSize` | TABLE-VALUES-SIZE |
| `matrixRowHeaders` | `pivotTable` | `objects.rowHeaders.fontSize` | MATRIX-ROWHEADER-SIZE |
| `matrixColumnHeaders` | `pivotTable` | `objects.columnHeaders.fontSize` | MATRIX-COLHEADER-SIZE |
| `matrixValues` | `pivotTable` | `objects.values.fontSize` | MATRIX-VALUES-SIZE |
| `tableMatrixTotals` | `tableEx`, `pivotTable` | `objects.total.fontSize` | TABLE-TOTAL-SIZE, MATRIX-TOTAL-SIZE |

The validator compares the value written in `visual.json`. If the property is absent it compares the value inherited from the registered theme (TH-001); if that cannot be resolved the result is NOT VERIFIED, never PASS (only `CHART-VALAXIS-START` is `absentMeansPass`). Guidance (not machine-enforced): set the properties above explicitly on every visual so results do not depend on theme resolution.

### 9.1 Components with properties but no config rule

These properties were verified with the CLI but have no rule ID. Apply the scale as Guidance (not machine-enforced) and confirm in review.

| Component | Property |
|---|---|
| `kpiCategoryLabel` and `kpiCalloutValue` on classic `card` | `card.categoryLabels.fontSize` and `card.labels.fontSize` |
| `navigationButtons` | `pageNavigator.text.fontSize`, `bookmarkNavigator.text.fontSize`, `actionButton.text.fontSize` |
| `legendValues` on pie, donut, treemap, azureMap | `legend.fontSize` (`CHART-LEGEND-SIZE` covers cartesian charts only) |
| Total styling on matrix beyond `total` | `pivotTable.columnTotal.fontSize`, `pivotTable.subTotals.fontSize` |
| `reportTitle`, `pageTitle`, `sectionHeading`, `footer`, `lastRefresh` | Text box: `textbox` `objects.text.fontSize`, `fontFamily`, `color` (verified). Rich-text runs inside the box may override these, and weight has no verified property, so confirm in Desktop. Requires manual verification |

### 9.2 Unsupported native properties

| Component | Issue | Tier |
|---|---|---|
| `legendTitle` (14, Semibold) | The verified `legend` object has `showTitle`, `titleText`, `fontFamily`, `fontSize` but no separate title size or weight. `legend.fontSize` (13) applies. | Unsupported native property. Guidance (not machine-enforced): turn `showTitle` off unless the legend needs a title |
| `tooltipTitle` (16) and `tooltipValues` (13) in the default tooltip | `visualContainerObjects.visualTooltip` offers one `fontSize` plus separate title and value colors | Unsupported native property. Use a report-page tooltip, where each element is a visual or text box formatted from the scale |
| `calloutValue` on `gauge` | `gauge.calloutValue` has no `fontSize` property | Unsupported native property |
| Font weight rendering | Depends on the family name and bold toggle per visual | Requires manual verification (`unsupportedNativeTargets`) |

## Validation

| Check ID | What it verifies | Tier |
|---|---|---|
| TY-* (rule IDs from `formattingRules`: VC-TITLE-FONT-SIZE, VC-TITLE-FONT-FAMILY, VC-SUBTITLE-FONT-SIZE, CARD-VALUE-SIZE, CARD-VALUE-FONT, CARD-LABEL-SIZE, CARD-REFLABEL-VALUE-SIZE, CARD-REFLABEL-TITLE-SIZE, CARD-REFLABEL-DETAIL-SIZE, SLICER-HEADER-SIZE, SLICER-HEADER-FONT, SLICER-ITEMS-SIZE, SLICER-ITEMS-FONT, CHART-CATAXIS-LABEL-SIZE, CHART-CATAXIS-TITLE-SIZE, CHART-VALAXIS-LABEL-SIZE, CHART-VALAXIS-TITLE-SIZE, CHART-DATALABEL-SIZE, CHART-LEGEND-SIZE, TABLE-HEADER-SIZE, TABLE-VALUES-SIZE, TABLE-TOTAL-SIZE, MATRIX-ROWHEADER-SIZE, MATRIX-COLHEADER-SIZE, MATRIX-VALUES-SIZE, MATRIX-TOTAL-SIZE) | Font sizes equal the scale; `CARD-VALUE-SIZE` accepts 36 to 44; font families are in `allowedFontFamilies` | Mandatory |
| CL-001 | Text colors come from the approved palette | Mandatory |
| CL-002 | Text contrast on the default visual background meets 4.5:1 (3.0:1 for large text) | Mandatory |
| TH-001 | The enterprise theme that supplies inherited font defaults is registered | Tier set by the script; config gives no tier |
| SC-001 | PBIR schema validation with `powerbi-report-author validate` | Tier set by the script; config gives no tier |

Not checked automatically (Requires manual verification): Semibold and Bold rendering, ellipsis truncation, text box fonts, tooltip fonts, readability at 1366 x 768.

## Do not

- Do not use any typeface except Segoe UI, Segoe UI Semibold and Segoe UI Bold.
- Do not use any text smaller than 11 pt.
- Do not shrink fonts to fit an overcrowded visual or page; change the content or layout instead.
- Do not invent intermediate sizes or a different size per page.
- Do not use `#9CA3AF` for essential text.
- Do not use italic or underline for emphasis, or red-only text to signal a problem.
- Do not hard-code text colors outside the approved palette.
- Do not wrap table values (`values.wordWrap` stays off) or leave visual titles unwrapped.
- Do not rely on theme inheritance alone; an unresolved inherited value is reported NOT VERIFIED.
