# 03 - Color Palette Standards

## Purpose

Defines the approved colors, what each is used for, and how color is applied to states, status and categories so reports are consistent, accessible and brand-ready. This document explains the values in the config; it never redefines them. If a hex value here disagrees with the JSON, the JSON wins.

## Config source

| Topic | JSON path |
|---|---|
| Palette status and override rule | `config/design-tokens.json` -> `tokenSet.paletteStatus`, `tokenSet.paletteOverride` |
| Core, text, surface and table colors | `colors.*` |
| Status colors and their meaning | `colors.status.*`, `colors.statusMeaning` |
| Categorical, sequential, diverging palettes | `colors.categorical`, `colors.sequential`, `colors.diverging` and their notes |
| Interaction states | `colors.states.*` |
| Approved neutral tints | `colors.approvedNeutralTints` |
| Surfaces | `surfaces.*` |
| Accessibility thresholds | `accessibility.*` |
| Color-related PBIR rules | `config/visual-standards.json` -> `formattingRules[]` (CL rules below) |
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

`colors.tier` and `accessibility.tier` are `mandatory`. `tokenSet.paletteStatus` is `provisional`: the values are the current enterprise defaults and can be replaced centrally (section 10).

Contrast ratios in this document are calculated WCAG 2.x ratios for information; the enforced thresholds are in section 8.

---

## 1. Core, text and surface colors

| Role | Config path | Hex | Use |
|---|---|---|---|
| Primary | `colors.primary` | `#18354C` | Brand anchor, first series, selected state, headings |
| Secondary | `colors.secondary` | `#477C9E` | Second series, hover border, supporting emphasis |
| Accent | `colors.accent` | `#38A3A5` | Third series, highlights; use sparingly |
| Page background | `colors.pageBackground` (`surfaces.pageBackground`) | `#F5F6F8` | Page canvas, alternate table rows, disabled fill |
| Visual background | `colors.visualBackground` (`surfaces.visualBackground`) | `#FFFFFF` | Visual container fill |
| Border | `colors.border` (`surfaces.visualBorderColor`) | `#E2E5E9` | Visual border, gridlines, table horizontal lines |
| Text primary | `colors.textPrimary` | `#18354C` | Titles, values, key text |
| Text secondary | `colors.textSecondary` | `#475569` | Subtitles, axis text, legend, footer |
| Text on dark | `colors.textOnDark` | `#FFFFFF` | Text on selected or dark fills |
| Text disabled | `colors.textDisabled` | `#9CA3AF` | Disabled controls and "Not available" markers only |
| Table header background | `colors.tableHeaderBackground` | `#E9EEF3` | Table and matrix column headers, hover fill |
| Table alternate row | `colors.tableAlternateRowBackground` | `#F5F6F8` | Banded table and matrix rows |

Approved neutral tints (`colors.approvedNeutralTints`): `#FFFFFF`, `#F5F6F8`, `#E9EEF3`, `#E2E5E9`, `#CBD5E1`. Use them for dividers, shapes and backgrounds when a neutral is needed. They are Mandatory members of the approved palette (CL-001).

Rules (all Mandatory unless noted):

- Use only colors that appear in `colors.*`. A color that is not in the palette is reported by CL-001.
- Page, visual and border colors are fixed by `surfaces.*`; see [04-visual-formatting.md](04-visual-formatting.md).
- Reports never override palette values locally; see section 10.

## 2. Status colors

| Status | Config path | Hex | Meaning | Contrast on `#FFFFFF` (calculated) |
|---|---|---|---|---|
| Favorable | `colors.status.favorable` | `#16805D` | Business outcome is good (on plan, under cost, ahead) | 4.91:1 |
| Warning | `colors.status.warning` | `#D97706` | At risk, needs attention | 3.19:1 |
| Unfavorable | `colors.status.unfavorable` | `#C53030` | Business outcome is bad (over cost, late, below target) | 5.47:1 |
| Information | `colors.status.information` | `#2563EB` | Informational highlight, no judgment | 5.17:1 |
| Neutral | `colors.status.neutral` | `#64748B` | No change, not assessed, on target without judgment | 4.76:1 |
| Not available | `colors.status.notAvailable` | `#9CA3AF` | Value unavailable or not applicable | 2.54:1 |

`colors.statusMeaning`: status colors express business meaning (favorable or unfavorable), not arithmetic sign. A positive number is not automatically favorable; for example, a cost overrun is unfavorable. Status colors are Mandatory (`colors.tier`); the assignment of a status to a number is a business rule defined in a status measure.

Usage rules:

- Do not use status colors for categories (`colors.categoricalNote`). Reserve them for status.
- The warning color (3.19:1 on white, 2.95:1 on `#F5F6F8`) and the not-available color (2.54:1) are below 4.5:1. Use them for fills, icons, bars or markers with a text label in `textPrimary`; do not use them as small text color. Warning text is acceptable only at 18 pt or larger on white (3.0:1 minimum for large text).
- `#9CA3AF` is below 4.5:1 on white. It is only for "Not available" markers and disabled elements, never for essential text.

## 3. Categorical palette

`colors.categorical` is an ordered list. Order is fixed: assign colors in this order and never reorder.

| Position | Hex | Contrast on `#FFFFFF` (calculated) |
|---|---|---|
| 1 | `#18354C` | 12.71:1 |
| 2 | `#477C9E` | 4.52:1 |
| 3 | `#38A3A5` | 3.02:1 |
| 4 | `#8E6C8A` | 4.50:1 |
| 5 | `#C9A227` | 2.42:1 |
| 6 | `#6B8F71` | 3.63:1 |
| 7 | `#A44A6B` | 5.57:1 |
| 8 | `#7B8794` | 3.66:1 |

Rules:

- **Consistent categories** (Mandatory, `colors.categoricalNote`): the same business category keeps the same color on every page and every visual. Assign colors by category value (series or data point color), not by position in a sorted result, so a re-sort or filter does not shift colors.
- Use the first colors for the most important series. Guidance (not machine-enforced): keep a chart to the number of colors a reader can tell apart; beyond eight series group the tail into "Other" using `#7B8794` (position 8) or reduce the series count.
- Position 5 (`#C9A227`) is below the 3.0:1 non-text threshold on white (`accessibility.minimumNonTextContrastRatio`). Guidance (not machine-enforced): when it is used for a series, add a data label or a distinguishing marker or pattern; use positions 1 to 4, 6 to 8 where a series must be identified by color alone.
- Series and data point colors are set with the `dataPoint` object (`defaultColor`, `fill`) and line `strokeColor` in `lineStyles` (verified property names).

## 4. Sequential palette

`colors.sequential` runs light to dark for a single measure from low to high.

| Step | Hex | Readable cell text (calculated ratio) |
|---|---|---|
| 1 | `#E8F1F6` | `textPrimary` (11.10:1) |
| 2 | `#C3DAE7` | `textPrimary` (8.78:1) |
| 3 | `#9CC1D7` | `textPrimary` (6.67:1) |
| 4 | `#6FA2C2` | `textPrimary` (4.61:1) |
| 5 | `#477C9E` | `textOnDark` (4.52:1) |
| 6 | `#2F5E7D` | `textOnDark` (6.96:1) |
| 7 | `#18354C` | `textOnDark` (12.71:1) |

The text-color column is Guidance (not machine-enforced), derived from the contrast calculation.

Use for heat-map matrices, choropleth and bubble intensity, and ranges of one measure. Keep low = light and high = dark on every page. Do not use red/green logic on a sequential scale.

## 5. Diverging palette

`colors.diverging`: `#18354C`, `#477C9E`, `#9CC1D7`, `#F5F6F8`, `#D2B7CE`, `#8E6C8A`, `#5E3F5A`. The center `#F5F6F8` is the neutral midpoint.

`colors.divergingNote`: neutral diverging scale that does not imply good or bad. Use status colors only when business meaning is defined.

- Use diverging for deviation around a meaningful midpoint (for example variance to plan or change versus prior period) when no good or bad judgment is defined.
- When good or bad is defined, use status colors with a status measure instead (section 7).
- Guidance (not machine-enforced): put `textOnDark` on `#18354C`, `#477C9E`, `#8E6C8A`, `#5E3F5A` and `textPrimary` on the other three steps. `#8E6C8A` with white text is about 4.5:1 and borderline, so prefer `textPrimary` on lighter steps or a label outside the cell.

## 6. Interaction states

`colors.states` defines fill, text and border for each state.

| State | Fill | Text | Border | Tier |
|---|---|---|---|---|
| Selected | `#18354C` | `#FFFFFF` | `#18354C` | Mandatory (`colors.tier`) |
| Unselected | `#FFFFFF` | `#475569` | `#E2E5E9` | Mandatory |
| Hover | `#E9EEF3` | `#18354C` | `#477C9E` | Requires manual verification (`colors.states.hoverTier`) |
| Disabled | `#F5F6F8` | `#9CA3AF` | `#E2E5E9` | Mandatory; the disabled text is exempt from the essential-text rule because it is a disabled marker |

- Hover styling is limited to specific visuals such as buttons and is not exposed uniformly (`unsupportedNativeTargets`), so hover colors are Requires manual verification.
- Buttons and button slicers expose per-state selectors in PBIR (`fill`, `outline`, `text` with `default`, `hover`, `selected`, `disabled` on `actionButton`, `pageNavigator`, `bookmarkNavigator`; `default`, `hover`, `press`, `selected`, `mixed` on `advancedSlicerVisual`). Map the states above to those selectors.
- Selected state must not rely on color alone: the selected fill also changes text color and contrast (dark fill, white text). See [11-navigation-and-interactions.md](11-navigation-and-interactions.md).

## 7. Conditional formatting

| Rule | Tier |
|---|---|
| Use colors from `colors.status` for business meaning. The meaning is decided by a status measure (for example a measure that returns "Favorable", "Warning" or "Unfavorable"), not by the sign of the number. | Mandatory (`colors.statusMeaning`) |
| A cost overrun or schedule slip is unfavorable even though the value is positive; a negative variance can be favorable (for example, cost under budget). | Mandatory |
| Drive the color from a model measure (field value or rules based on a measure) so the logic is reviewable. Keep the measure in the conditional formatting display folder (`07 - Conditional Formatting` in `semanticModel.displayFolders.preferredTemplate`). | Recommended default |
| Return only hex values that are in `colors.status` or the approved palette from a color measure. | Mandatory (CL-001) |
| Use sequential or diverging palettes for intensity or deviation without judgment. | Recommended default |
| Pair every status color with text, an icon or a shape (section 9). | Mandatory (`accessibility.statusMustNotRelyOnColorAlone`) |
| Do not color negative numbers red by default; negative values use a leading minus (see [05-data-formatting.md](05-data-formatting.md)). | Mandatory |
| Use `neutral` or `notAvailable` when a value is blank or not assessed, not `favorable` or `unfavorable`. | Recommended default |

## 8. Accessibility thresholds

| Rule | Config path | Value | Check |
|---|---|---|---|
| Normal text contrast | `accessibility.minimumTextContrastRatio` | 4.5 | CL-002 |
| Large text contrast | `accessibility.minimumLargeTextContrastRatio` | 3.0 | CL-002 |
| Large text starts at | `accessibility.largeTextMinimumPoints` | 18 pt | CL-002 |
| Non-text contrast (icons, bars, borders that convey meaning) | `accessibility.minimumNonTextContrastRatio` | 3.0 | Requires manual verification |
| Status not by color alone | `accessibility.statusMustNotRelyOnColorAlone` | true | Requires manual verification |

Tier is Mandatory (`accessibility.tier`). `accessibility.tierNotes`: contrast of text on the default visual background is checked automatically; tab order, screen reader behavior and resolution fit are Requires manual verification.

Calculated ratios of the text colors: `textPrimary` 12.71:1 and `textSecondary` 7.58:1 on `#FFFFFF`; 11.75:1 and 7.01:1 on `#F5F6F8`. `#9CA3AF` is 2.54:1 on white and 2.35:1 on `#F5F6F8`, so it fails the 4.5:1 text threshold and may never carry essential text.

The visual border (`#E2E5E9`) is 1.26:1 on white. It is decorative container chrome, not information. Do not use a border or divider color alone to convey data.

## 9. Color-blind-friendly design

Never rely on color alone (`accessibility.statusMustNotRelyOnColorAlone`, Mandatory; review is Requires manual verification).

- Favorable (`#16805D`) and unfavorable (`#C53030`) are a red-green pair that is hard to separate for common color-vision differences. Always add an icon (up, down, check, warning), a shape or a text label such as "Over budget".
- Add data labels or direct labels to chart series that must be identified, rather than relying on legend color.
- Use position, order, line style or markers in addition to hue when two series sit close together.
- Neutral (`#64748B`) and not-available (`#9CA3AF`) look similar to many readers; the "Not available" case must also show text (for example "N/A", see [05-data-formatting.md](05-data-formatting.md)).
- Do not combine status colors with categorical colors in one chart; hues then carry two meanings.
- Test pages in a color-vision simulator or grayscale. Guidance (not machine-enforced).

## 10. Central corporate branding override

`tokenSet.paletteOverride`: approved corporate branding may replace the palette centrally by editing `config/design-tokens.json` and `themes/enterprise-powerbi-theme.json` together. Reports must never override palette values locally. `tokenSet.paletteStatus` is `provisional`.

Procedure (Guidance (not machine-enforced), except the rules quoted above):

1. Obtain brand approval and record it.
2. Edit the `colors.*` values in `config/design-tokens.json` (core, text, status, categorical, sequential, diverging, states, neutral tints) in one change.
3. Edit `themes/enterprise-powerbi-theme.json` in the same change so the two stay in sync; this is what TH-001 relies on.
4. Recalculate contrast for every text and background pairing against section 8, and update tokens that fall below the thresholds.
5. Change `tokenSet.version` and, when final, `tokenSet.paletteStatus`.
6. Update the contrast figures in the standards documents that quote them (this file and [02-typography.md](02-typography.md)); hex values are read from the JSON, so no other number should be duplicated.
7. Re-run `validate-report.py` on a sample of reports and register the new theme version in each report.

Do not edit palette values in an individual report, a visual or a bookmark. Do not add colors outside `colors.*`; request a central change instead.

## 11. PBIR color properties

Names verified with `powerbi-report-author formatting describe-object` or in `formattingRules`.

| Element | Property | Rule ID | Expected |
|---|---|---|---|
| Visual background | `visualContainerObjects.background.color` | VC-BACKGROUND-COLOR | `surfaces.visualBackground` |
| Visual border | `visualContainerObjects.border.color` | VC-BORDER-COLOR | `surfaces.visualBorderColor` |
| Gridlines | `objects.valueAxis.gridlineColor` | CHART-VALAXIS-GRIDLINE-COLOR | `colors.border` |
| Table and matrix header fill | `objects.columnHeaders.backColor` | TABLE-HEADER-BACK | `colors.tableHeaderBackground` |
| Alternate row fill | `objects.values.backColorSecondary` | TABLE-ALT-ROW | `colors.tableAlternateRowBackground` |
| Horizontal gridlines in tables | `objects.grid.gridHorizontalColor` | TABLE-GRID-HORIZONTAL-COLOR | `colors.border` |
| Series and data points | `objects.dataPoint.defaultColor`, `objects.dataPoint.fill` | CL-001 | `colors.categorical` |
| Waterfall increase, decrease, total | `objects.sentimentColors.increaseFill`, `decreaseFill`, `totalFill`, `otherFill` | CL-001 | See below |
| KPI visual status | `objects.status.goodColor`, `neutralColor`, `badColor` | CL-001 | `colors.status.favorable`, `neutral`, `unfavorable` |

Guidance (not machine-enforced): on a waterfall, `increaseFill` and `decreaseFill` express direction, not judgment, so use the neutral diverging or categorical colors unless increase is defined as favorable for that measure. On a KPI visual set `direction` to match the business definition of good so status colors follow meaning, not sign.

## Validation

| Check ID | What it verifies | Tier |
|---|---|---|
| CL-001 | Every color used is in the approved palette (core, status, categorical, sequential, diverging, states, approved neutral tints) | Mandatory (`colors.tier`) |
| CL-002 | Text contrast is at least 4.5:1, or 3.0:1 for text of 18 pt or larger, on the default visual background | Mandatory |
| PG-004 | Page background equals `surfaces.pageBackground` | Mandatory |
| TH-001 | Enterprise theme is registered so inherited colors resolve | Tier set by the script; config gives no tier |
| AC-001, AC-002 | Alt text and visual titles (non-color cues) | Mandatory |
| VC-BACKGROUND-COLOR, VC-BORDER-COLOR, CHART-VALAXIS-GRIDLINE-COLOR, TABLE-HEADER-BACK, TABLE-ALT-ROW, TABLE-GRID-HORIZONTAL-COLOR | Surface, gridline and table colors (formatting rules in `formattingRules`) | Mandatory |
| SC-001 | PBIR schema validation with `powerbi-report-author validate` | Tier set by the script; config gives no tier |

Not checked automatically (Requires manual verification): hover colors, non-text contrast, color-blind legibility, consistent category colors across pages, status colors pairing with text or icons.

## Do not

- Do not use any color outside `colors.*` and the approved neutral tints.
- Do not override palette values in a report; change them centrally.
- Do not use status colors for categories, or categorical colors for status.
- Do not infer favorable or unfavorable from the sign of a number.
- Do not use `#9CA3AF` for essential text, and do not use warning or not-available colors for small text.
- Do not convey meaning by color alone; add text, an icon or a shape.
- Do not change a category's color between pages or visuals, or reorder the categorical palette.
- Do not use red for all negative numbers by default.
- Do not use shadows, gradients or decorative fills to add emphasis outside the palette.
