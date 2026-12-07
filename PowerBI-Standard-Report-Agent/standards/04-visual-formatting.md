# 04 - Visual Formatting Standards

## Purpose

Defines how every visual type is sized, formatted and used so reports are consistent, readable and checkable. Part A sets the container standards shared by all visuals. Part B gives the per-visual standards for all 41 entries in `visualTypes`, with dedicated subsections for KPI cards, slicers, bar and column charts, line charts, and tables and matrices. This document explains the config; it never redefines a value. If a number here disagrees with the JSON, the JSON wins.

## Config source

| Topic | JSON path |
|---|---|
| Surfaces (background, border, radius, shadow) | `config/design-tokens.json` -> `surfaces.*` |
| Internal padding, spacing, grid | `layout.*` |
| Type scale | `typography.components.*` |
| Colors | `colors.*` |
| Accessibility and performance | `accessibility.*`, `performance.*` |
| Visual groups | `config/visual-standards.json` -> `groups.*` |
| Size variants | `sizeVariants.kpiCard`, `sizeVariants.slicer`, `sizeVariants.barColumnLine`, `sizeVariants.tableMatrix` |
| Per-visual dimensions | `visualTypes.<key>.min`, `.recommended`, `.maxPractical` |
| PBIR property rules | `formattingRules[]` |
| Targets that cannot be enforced | `unsupportedNativeTargets[]` |
| Slicer behavior | `interaction.*` |
| Number formats | `config/data-format-standards.json` (see [05-data-formatting.md](05-data-formatting.md)) |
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

`surfaces.tier` is `mandatory`. Dimensions in `visualTypes` and `sizeVariants` are design targets in canvas pixels (`recommended`) unless a group says otherwise; `sizeVariants.kpiCard.tier` is `mandatory`. Dimensions are written *width* × *height*.

How to read property names: `visualContainerObjects.<object>.<property>` is shared container formatting; `objects.<object>.<property>` is visual-specific. Names were verified in the config or with `powerbi-report-author formatting describe-object <pbirVisualType> <object>`. Where a property was not found, this document says **Unsupported native property** instead of guessing. Run `powerbi-report-author formatting list-objects <type>` and `describe-object` to confirm names before authoring.

---

# Part A - Global container standards

These apply to every visual in `groups.dataVisuals`. Validator rules (`VC-*`) are scoped to `groups.dataVisuals`; slicers and chrome visuals are not in that group, so the same surface values apply to them by review (section A.3).

## A.1 Surfaces

| Element | PBIR property | Standard | Config path | Rule ID | Tier |
|---|---|---|---|---|---|
| Background color | `visualContainerObjects.background.color` | `#FFFFFF` | `surfaces.visualBackground` | VC-BACKGROUND-COLOR | Mandatory |
| Background transparency | `visualContainerObjects.background.transparency` | Leave at 0 (opaque) | n/a | none | Guidance (not machine-enforced) |
| Border color | `visualContainerObjects.border.color` | `#E2E5E9` | `surfaces.visualBorderColor` | VC-BORDER-COLOR | Mandatory |
| Border width | `visualContainerObjects.border.width` | 1 | `surfaces.visualBorderWidth` | VC-BORDER-WIDTH | Mandatory |
| Corner radius | `visualContainerObjects.border.radius` | 8 | `surfaces.visualCornerRadius` | VC-BORDER-RADIUS | Mandatory |
| Drop shadow | `visualContainerObjects.dropShadow.show` | false (off) | `surfaces.visualShadow` | VC-SHADOW-OFF | Mandatory |
| Internal padding | `visualContainerObjects.padding.top`, `bottom`, `left`, `right` | 16 on each side | `layout.internalVisualPadding` | none | Requires manual verification (`unsupportedNativeTargets`) |

`visualContainerObjects.border.show` must be true for the border to render. Some visuals add inner padding of their own, so confirm the 16 px result in Desktop.

## A.2 Title, subtitle and metadata

| Element | PBIR property | Standard | Config path | Rule ID | Tier |
|---|---|---|---|---|---|
| Title present | `visualContainerObjects.title.show`, `.text` | Every data visual has a title | `accessibility.requireVisualTitles` | AC-002 | Mandatory |
| Title size | `visualContainerObjects.title.fontSize` | 18 | `typography.components.visualTitle.size` | VC-TITLE-FONT-SIZE | Mandatory |
| Title family and weight | `title.fontFamily`, `title.bold` | Segoe UI Semibold, not bold | `typography.components.visualTitle.weight`, `typography.weightMapping` | VC-TITLE-FONT-FAMILY | Mandatory; weight rendering is Requires manual verification |
| Title color | `title.fontColor` | `#18354C` | `colors.textPrimary` | CL-001 | Mandatory |
| Title alignment | `title.alignment` | Left | `typography.alignment.text` | none | Recommended default |
| Title wrap | `title.titleWrap` | On | `typography.wordWrap.titles` | none | Mandatory (`typography.tier`) |
| Subtitle size | `visualContainerObjects.subTitle.fontSize` | 14 when a subtitle is used | `typography.components.visualSubtitle.size` | VC-SUBTITLE-FONT-SIZE | Mandatory |
| Subtitle family, color | `subTitle.fontFamily`, `subTitle.fontColor` | Segoe UI Regular, `#475569` | `typography.components.visualSubtitle`, `colors.textSecondary` | CL-001 | Mandatory |
| Alt text | `visualContainerObjects.general.altText` | Required on data visuals | `accessibility.requireAltTextOnDataVisuals` | AC-001 | Mandatory |

Title content (Guidance (not machine-enforced)): a title names the measure and the grain in business words ("Cost by Project Phase"). Use the subtitle for unit, period or filter context ("USD, fiscal year to date"). Dynamic titles come from a measure in the `08 - Dynamic Titles` folder. Decorative and chrome visuals listed in `groups.decorativeAllowedWithoutTitle` (`textbox`, `shape`, `basicShape`, `image`, `actionButton`, `pageNavigator`, `bookmarkNavigator`) do not need a title.

Alt text (Guidance (not machine-enforced)): describe what the visual shows and the key takeaway, not its type or color. Decorative visuals have no alt text requirement.

## A.3 Slicers, chrome and special visuals

- `groups.dataVisuals` does not contain slicers or chrome. Apply the same surface values to slicers (background `#FFFFFF`, border `#E2E5E9` width 1, radius 8, no shadow) by review. Whether AC-002 expects a container title on slicers is not stated in config; use the slicer header (14 Semibold) as the visible title and set alt text. Confirm the outcome in the validator output.
- Chrome visuals (text box, shape, image, button, navigators) take no container border, radius or shadow unless they are card-like panels. That choice is Guidance (not machine-enforced).

## A.4 Shared behaviors (all data visuals)

| Topic | Standard | Tier |
|---|---|---|
| Visual header icons (`visualContainerObjects.visualHeader`) | No config standard. Keep the default unless a business need exists | Guidance (not machine-enforced) |
| Default tooltip | Use the built-in tooltip for field values. Add a report-page tooltip (320 × 240, section B.9) only when extra detail is needed | Guidance (not machine-enforced) |
| Interactions | Cross-filtering is the default. Turn off interactions where a visual filtering another would mislead (for example a KPI total filtered by a chart). Slicers are synchronized where the same filter applies and each page has a reset mechanism (`interaction.slicerSyncRequired`, `interaction.resetMechanismRequired`) | Recommended default; behavior is Requires manual verification |
| Display units | Set explicit display units on every labelled axis, data label and card value. Avoid Auto where values are compared across visuals (`valueRules.displayUnits`) | Mandatory by this standard (`valueRules.displayUnits` carries no tier field); see [05-data-formatting.md](05-data-formatting.md) |
| Decimal precision | Use the same precision for the same metric on every visual and page (`valueRules.decimalPrecision`) | Mandatory by this standard (no tier field in config) |
| Visuals per page | Target 15, hard limit 25, excluding textboxes, shapes, images and buttons (`performance.*`) | Recommended default (PF-001) |
| Categories per chart | Up to 30 (`performance.maxHighCardinalityCategories`); use Top N, grouping or a table beyond that | Recommended default |
| Sizing | Dimensions are design targets (`visualTypes`); a visual smaller than its `min` is reported by VZ-006 | Recommended default |

Display-unit properties are `labelDisplayUnits` (and `labelPrecision` for decimals) on `labels`, `categoryAxis`, `valueAxis`, `value` (card). The verified enum values are `0`, `1`, `1000`, `1000000`, `1000000000`, `1000000000000` and `-1`; by Power BI convention `0` is Auto and `1` is None (confirm in Desktop). When the model format string already scales (for example `$#,##0.0,,"M"`), set display units to None so the value is not scaled twice. That interplay is Guidance (not machine-enforced).

---

# Part B - Per-visual standards

Every visual inherits Part A. Each family below states what changes. Dimensions come from `visualTypes` exactly; the "Native objects" columns list object names verified with the CLI. The coverage index at the end of Part B maps all 41 keys to a section.

Attributes covered for every visual: use cases, when not to use, dimensions, title, subtitle, background, border, radius, padding, data labels, axes, legend, gridlines, display units, decimal precision, conditional formatting, sorting, tooltip, interactions, accessibility, performance, supported native properties, allowed exceptions, validation. Family tables answer these; per-visual tables add use cases, dimensions, properties and exceptions.

## B.1 Cards: `newCard`, `classicCard`, `multiRowCard`, `kpi`

### B.1.1 Family standard

| Attribute | Standard | Tier |
|---|---|---|
| Container (title, subtitle, background, border, radius, padding) | Part A unchanged. Title decision: see B.1.2 | Mandatory |
| Data labels, axes, legend, gridlines | Not applicable | n/a |
| Display units, decimals | Explicit display units and one precision per metric. Currency and `$#,##0.0,,"M"` style formats come from the model | Mandatory |
| Conditional formatting | Status colors from a status measure; never sign alone; pair with an icon or text (see [03-color-palette.md](03-color-palette.md)) | Mandatory |
| Sorting | Not applicable (single value). Multi-row card follows the order of its fields | n/a |
| Tooltip | Default tooltip or a report-page tooltip for the breakdown behind the number | Guidance (not machine-enforced) |
| Interactions | Cards normally receive filters and do not filter others (turn off card to chart interactions where unneeded) | Guidance (not machine-enforced) |
| Accessibility | AC-001 alt text, AC-002 title, 4.5:1 text contrast, status not by color alone | Mandatory |
| Performance | One measure per card; avoid many cards with heavy measures. A KPI row of 4 to 6 cards is the norm | Recommended default |
| Row height | All cards in a row have equal height (`sizeVariants.kpiCard.equalHeightWithinRow`) | Mandatory (VZ-007) |

### B.1.2 KPI card standard (`cardVisual`, the New Card)

Size variants (`sizeVariants.kpiCard`):

| Variant | Config path | Width × Height |
|---|---|---|
| Small | `sizeVariants.kpiCard.small` | 220 × 120 |
| Medium | `sizeVariants.kpiCard.medium` | 360 × 144 |
| Large | `sizeVariants.kpiCard.large` | 456 × 160 |
| Default height | `sizeVariants.kpiCard.defaultHeight` | 144 |
| Equal height within a row | `sizeVariants.kpiCard.equalHeightWithinRow` | true |

Tier: Mandatory (`sizeVariants.kpiCard.tier`); equal height is checked by VZ-007, minimum size by VZ-006. Dimensions are design targets in the sense that Power BI does not lock sizes; a row mixes only widths, not heights. In the layout example (see [01-page-layout.md](01-page-layout.md)) the cards are 456 wide on the 3-column span and 144 high, so the default height governs.

| Element | PBIR property | Standard | Rule ID | Tier |
|---|---|---|---|---|
| Callout value size | `objects.value.fontSize` | 40 (range 36 to 44) | CARD-VALUE-SIZE | Mandatory |
| Callout value family | `objects.value.fontFamily` | Segoe UI Semibold | CARD-VALUE-FONT | Mandatory |
| Callout value color | `objects.value.fontColor` | `#18354C` | CL-001 | Mandatory |
| Category label size | `objects.label.fontSize` | 16 (Regular, `#475569`) | CARD-LABEL-SIZE | Mandatory |
| Reference label sizes | `objects.referenceLabelValue.valueFontSize`, `objects.referenceLabelTitle.titleFontSize`, `objects.referenceLabelDetail.detailFontSize` | 13 (Regular, `#475569`) | CARD-REFLABEL-VALUE-SIZE, CARD-REFLABEL-TITLE-SIZE, CARD-REFLABEL-DETAIL-SIZE | Mandatory |
| Alignment | `objects.value.horizontalAlignment`, `objects.label.horizontalAlignment` | Left | none | Recommended default (`typography.alignment.kpiDefault`) |
| Value format | `objects.value.labelDisplayUnits`, `labelPrecision`, `customFormatString`, `showBlankAs` | From the model format string; explicit display units; blank is not shown as 0 without business meaning | none | Mandatory (`valueRules`) |
| Padding | `visualContainerObjects.padding.*` | 16 | none | Requires manual verification |

Content rules (Guidance (not machine-enforced)):

- A KPI card shows one primary value, an optional comparison (for example versus plan or prior period) in the reference label, and an optional trend. Do not add a second primary value.
- **Name the KPI once.** Either the container title (18) or the category label (16) carries the KPI name, not both with the same text. With 16 px padding, a 144 px card leaves about 112 px of inner height; a 24 px title line, a 21 px label, the 53 px callout and a 17 px reference line (approximate line heights at about 1.33 × the point size) already use about 115 px, so show one name. If the container title is hidden, give the card alt text (AC-001) and confirm how AC-002 treats it; config does not state this.
- A status indicator beside the value uses an icon or text as well as color (`accessibility.statusMustNotRelyOnColorAlone`).
- Do not shrink the callout below 36 pt to fit long numbers; use a larger display unit (`$#,##0.0,,"M"`) or the large variant.

Classic `card`: legacy; prefer `cardVisual` for new work (`visualTypes.classicCard.note`). Properties: `objects.categoryLabels.fontSize` (label), `objects.labels.fontSize` (value), `objects.labels.labelDisplayUnits`, `labelPrecision`. These have no rule ID; apply 16 and the 36 to 44 callout range by review.

### B.1.3 Per-visual details

| Visual (`visualTypes` key; PBIR type) | Use when | Do not use when | Min | Recommended | Max practical |
|---|---|---|---|---|---|
| New Card (`newCard`; `cardVisual`) | Headline KPI with label, reference comparison and optional trend | Several fields per row, or a long list of values | 220 × 120 | 360 × 144 | 928 × 160 |
| Classic Card (`classicCard`; `card`) | Maintaining an existing report that already uses it | New work | 220 × 120 | 360 × 144 | 456 × 160 |
| Multi-row Card (`multiRowCard`; `multiRowCard`) | A few related fields for one or a few entities (for example project details) | Comparing many entities (use a table) | 360 × 200 | 456 × 288 | 928 × 480 |
| KPI visual (`kpi`; `kpi`) | Value against a goal with a trend axis and status | A plain number with no goal | 220 × 144 | 360 × 160 | 456 × 240 |

| Visual | Native objects (verified) | Allowed exceptions and notes |
|---|---|---|
| `cardVisual` | `value`, `label`, `referenceLabel`, `referenceLabelValue`, `referenceLabelTitle`, `referenceLabelDetail`, `layout`, `padding`, `accentBar`, `divider`, `outline`, `spacing`, trend objects (`lineTrendVisual`, `barColumnTrendVisual`), `general` (`altText`) | Callout size 36 to 44. The `layout` object holds its own corner and padding properties; keep them consistent with Part A |
| `card` | `categoryLabels`, `labels`, `wordWrap`, `general` | Legacy; new work uses `cardVisual` |
| `multiRowCard` | `card` (`outlineStyle`, `barShow`, `cardPadding`, `cardBackground`), `cardTitle`, `dataLabels`, `categoryLabels`, `general` | `cardTitle.fontSize`, `dataLabels.fontSize`, `categoryLabels.fontSize` have no rule; use 16, 13 and 13 respectively per `kpiCategoryLabel` and `dataLabels` as Guidance (not machine-enforced) |
| `kpi` | `indicator` (`indicatorDisplayUnits`, `indicatorPrecision`, `fontSize`), `goals` (`showGoal`, `showDistance`, `direction`, `labelPrecision`), `trendline` (`show`, `transparency`), `status` (`direction`, `goodColor`, `neutralColor`, `badColor`), `lastDate` | Set `status.goodColor`, `neutralColor`, `badColor` to `colors.status.favorable`, `neutral`, `unfavorable`. Set `status.direction` to the business definition of good so color follows meaning, not sign. `kpi` recommended height 160 differs from the card default 144; do not mix it into a row of 144 px cards (VZ-007) |

Validation: VZ-006, VZ-007, VZ-001 to VZ-005, VC-* rules, CARD-* rules (`cardVisual` only), AC-001, AC-002, CL-001, CL-002, PF-001.

## B.2 Slicers: `slicerDropdown`, `slicerList`, `slicerButton`, `slicerDateRange`, `slicerRelativeDate`, `slicerNumericRange`

### B.2.1 Slicer standard

Size variants (`sizeVariants.slicer`, tier Recommended default):

| Variant | Config path | Width × Height |
|---|---|---|
| Small | `sizeVariants.slicer.small` | 220 × 80 |
| Medium | `sizeVariants.slicer.medium` | 300 × 80 |
| Large | `sizeVariants.slicer.large` | 360 × 80 |
| Date range | `sizeVariants.slicer.dateRange` | 400 × 80 |

Slicers sit in the slicer band (y = 88, height 80); see [01-page-layout.md](01-page-layout.md). Checked by VZ-008 (variant) and VZ-006 (minimum).

| Element | PBIR property | Standard | Rule ID | Tier |
|---|---|---|---|---|
| Title size | `objects.header.textSize` | 14 (Semibold, `#18354C`) | SLICER-HEADER-SIZE | Mandatory |
| Title family | `objects.header.fontFamily` | Allowed Segoe UI family | SLICER-HEADER-FONT | Mandatory |
| Value size | `objects.items.textSize` | 14 (Regular, `#18354C`) | SLICER-ITEMS-SIZE | Mandatory |
| Value family | `objects.items.fontFamily` | Allowed Segoe UI family | SLICER-ITEMS-FONT | Mandatory |
| Style | `objects.data.mode` | Chosen per slicer type (below) | none | Recommended default |
| Search | `objects.searchBox` (list styles) | On when a list exceeds `interaction.longListThreshold` (20) items | none | Recommended default (`interaction.searchEnabledForLongLists`) |
| Selection | `objects.selection.selectAllCheckboxEnabled`, `strictSingleSelect`, `singleSelect` | Multi-select unless the business rule needs one value. Note `singleSelect` is labelled "Multi-select with CTRL" in the schema; `strictSingleSelect` forces a single value | none | Guidance (not machine-enforced) |
| Default selection | n/a | Do not preset selections without a business requirement | none | Recommended default (`interaction.defaultSlicerSelectionsAllowedOnlyWithBusinessRequirement`) |
| Sync and reset | n/a | Synchronize slicers across pages where the filter is shared and provide a reset control | none | Recommended default (`interaction.slicerSyncRequired`, `interaction.resetMechanismRequired`); behavior is Requires manual verification |

Style is stored in `objects.data.mode`; the verified enum is `VerticalList`, `HorizontalList`, `Between`, `Before`, `After`, `Basic`, `Dropdown`, `Relative`, `Single`, `RelativeTime`, `RelativeDatePicker`. The visual type alone does not identify the slicer style (`groups.slicerStyleDiscriminator`). `Between` serves both date and numeric ranges, so the field data type separates `slicerDateRange` from `slicerNumericRange`.

Slicer container values (background, border, radius) follow Part A by review. A dropdown slicer exposes `objects.dropdown.borderColor` and `borderRadius`; keep them `#E2E5E9` and the same radius. Hover colors are Requires manual verification.

### B.2.2 Family standard

| Attribute | Standard | Tier |
|---|---|---|
| Title and subtitle | Slicer header (14 Semibold) is the visible title; no separate 18 pt container title | Guidance (not machine-enforced) |
| Data labels, axes, legend, gridlines | Not applicable | n/a |
| Display units, decimals | Numeric range slicers show the field's model format; dates use `dd MMM yyyy` (see [05-data-formatting.md](05-data-formatting.md)) | Mandatory |
| Conditional formatting | Not applicable. Selected and unselected states use `colors.states` (see [03-color-palette.md](03-color-palette.md)) | Mandatory |
| Sorting | Items sorted by the field's sort-by column (for example fiscal period by number) or alphabetical; never by selection state | Recommended default |
| Tooltip | None required | n/a |
| Interactions | Slicers filter all visuals on the page by default; use Edit interactions only to exclude a visual with a documented reason | Recommended default |
| Accessibility | Visible label, contrast 4.5:1, selection not by color alone (selected fill and text also change) | Mandatory |
| Performance | Avoid slicers on high-cardinality fields; use search or a hierarchy. Slicers count toward visuals per page | Recommended default |

### B.2.3 Per-visual details

| Visual (`visualTypes` key; PBIR type) | Use when | Do not use when | Min | Recommended | Max practical |
|---|---|---|---|---|---|
| Dropdown slicer (`slicerDropdown`; `slicer`) | Medium or long lists in the slicer band | Fewer than five options that users compare at a glance | 220 × 80 | 300 × 80 | 360 × 80 |
| List slicer (`slicerList`; `slicer`, `listSlicer`) | Short lists where all options should be visible | The slicer band (height 80 is too small); place in the content area | 220 × 160 | 300 × 336 | 360 × 688 |
| Button slicer (`slicerButton`; `advancedSlicerVisual`) | Few options such as status or phase, shown as tiles | Long lists | 220 × 80 | 928 × 80 | 1872 × 80 |
| Date range slicer (`slicerDateRange`; `slicer`) | Between dates on a date table column | Relative periods ("last 30 days") | 400 × 80 | 400 × 80 | 400 × 80 |
| Relative date slicer (`slicerRelativeDate`; `slicer`) | Rolling periods (this month, last 12 months) | Fixed historic ranges | 300 × 80 | 300 × 80 | 400 × 80 |
| Numeric range slicer (`slicerNumericRange`; `slicer`) | Between values on a numeric field | Fields with few discrete values | 300 × 80 | 360 × 80 | 400 × 80 |

| Visual | Native objects (verified) | Allowed exceptions and notes |
|---|---|---|
| `slicer` | `header`, `items`, `data`, `selection`, `searchBox`, `dropdown`, `date`, `dateRange`, `dateRangeText`, `numericInputStyle`, `relativeText`, `slider`, `selectionIcon`, `general` | Date, numeric input and relative text objects carry their own font properties (`date.textSize`, `numericInputStyle.textSize`, `relativeText.fontSize`); there is no rule ID, so apply 14 by review |
| `listSlicer` | `label`, `value`, `selection`, `search`, `pills`, `selectionBox`, `layout`, `padding`, `dropdownButton`, `dropdownMenu`, `expansionIcon` | Its font properties are `label.fontSize` and `value.fontSize`; SLICER-* rules are scoped to `slicer` only. Apply 14 by review |
| `advancedSlicerVisual` | `label`, `value`, `layout`, `selection`, `background`, `outline`, per-state selectors (`default`, `hover`, `press`, `selected`, `mixed`) | Same note as `listSlicer`. Map `colors.states` to the selectors; hover is Requires manual verification |

Validation: VZ-001 to VZ-006, VZ-008, SLICER-HEADER-SIZE, SLICER-HEADER-FONT, SLICER-ITEMS-SIZE, SLICER-ITEMS-FONT, CL-001, CL-002, PF-001.

## B.3 Bar and column charts: `clusteredBar`, `stackedBar`, `hundredStackedBar`, `clusteredColumn`, `stackedColumn`, `hundredStackedColumn`

### B.3.1 Bar and column standard

Size variants (`sizeVariants.barColumnLine`, tier Recommended default):

| Variant | Config path | Width × Height |
|---|---|---|
| Minimum | `sizeVariants.barColumnLine.minimum` | 456 × 300 |
| Standard | `sizeVariants.barColumnLine.standard` | 928 × 336 |
| Large | `sizeVariants.barColumnLine.large` | 1400 × 450 |

| Element | PBIR property | Standard | Rule ID | Tier |
|---|---|---|---|---|
| Value axis start | `objects.valueAxis.start` | 0 (absent means automatic, which starts at zero for these charts) | CHART-VALAXIS-START | Mandatory (`absentMeansPass`) |
| Gap between categories | `objects.categoryAxis.innerPadding` | 25 (percent) | CHART-CATAXIS-INNER-PADDING | Recommended default (severity info) |
| Category axis label size | `objects.categoryAxis.fontSize` | 13 | CHART-CATAXIS-LABEL-SIZE | Mandatory |
| Category axis title size | `objects.categoryAxis.titleFontSize` | 14 | CHART-CATAXIS-TITLE-SIZE | Mandatory |
| Value axis label size | `objects.valueAxis.fontSize` | 13 | CHART-VALAXIS-LABEL-SIZE | Mandatory |
| Value axis title size | `objects.valueAxis.titleFontSize` | 14 | CHART-VALAXIS-TITLE-SIZE | Mandatory |
| Data label size | `objects.labels.fontSize` | 13 | CHART-DATALABEL-SIZE | Mandatory |
| Legend size | `objects.legend.fontSize` | 13 | CHART-LEGEND-SIZE | Mandatory |
| Legend position | `objects.legend.position` | Top, TopCenter or TopRight | CHART-LEGEND-POSITION | Recommended default |
| Gridline color | `objects.valueAxis.gridlineColor` | `#E2E5E9` | CHART-VALAXIS-GRIDLINE-COLOR | Mandatory |
| Bar corner radius | None in the verified `clusteredColumnChart` objects | 2 to 4 px target. Only the container border radius (8) exists | none | Unsupported native property |
| Bar occupancy | Controlled indirectly by `categoryAxis.innerPadding` | 60 to 75 percent target; depends on category count and visual size | none | Unsupported native property |

Axis names follow PBIR roles: `categoryAxis` is the category axis (vertical on bar charts, horizontal on column charts) and `valueAxis` is the measure axis. Sizes are identical for both, so the orientation does not change the rule.

Guidance (not machine-enforced):

- Horizontal bars for ranked or long category names; columns for a few short categories or time.
- Sort ranked bars descending by the measure (with a sort-by key where a natural order exists); keep time chronological. Sort is set in the visual query, not in a formatting object.
- One series: use `#18354C` (first categorical color). Several series: use `colors.categorical` in fixed order with consistent category colors across pages. Highlight one bar with the accent color only when it carries a business message.
- Show data labels when values must be read exactly and categories are few; otherwise rely on the value axis. Labels use `labels.labelPosition` (verified values: `Auto`, `InsideEnd`, `OutsideEnd`, `InsideCenter`, `InsideBase`, `Above`, `Under`).
- A `innerPadding` of 25 leaves bars occupying roughly three quarters of each category band, at the upper end of the 60 to 75 percent target. This is an approximation; Requires manual verification.
- Gridlines: horizontal (value-axis) gridlines in `#E2E5E9`; no vertical gridlines on the category axis. Axis titles only when the unit or dimension is not obvious from the chart title.
- Stacked charts: limit segments to those a reader can distinguish; use `100%` stacked only when share of total is the message, and label the percent format `0.0%`.
- Never truncate the value axis; a bar's length encodes its value.

### B.3.2 Family standard

| Attribute | Standard | Tier |
|---|---|---|
| Container | Part A unchanged | Mandatory |
| Data labels | 13 pt Regular `#18354C`; optional; format from the model | Mandatory (size) |
| Axes | See B.3.1; value axis starts at 0 | Mandatory |
| Legend | Only with more than one series; position Top; 13 pt | Recommended default |
| Gridlines | Horizontal `#E2E5E9`; subtle; no vertical gridlines | Mandatory (color); Guidance (not machine-enforced) for visibility |
| Display units, decimals | Explicit; one precision per metric; 100% stacked uses `0.0%` | Mandatory |
| Conditional formatting | Highlight with palette or status colors tied to a measure; never by sign | Mandatory |
| Sorting | Descending for ranking; chronological or sort-by key for time and fiscal periods | Recommended default |
| Tooltip | Default tooltip or report-page tooltip with detail | Guidance (not machine-enforced) |
| Interactions | Cross-filter on; turn off to KPI cards when it would mislead | Guidance (not machine-enforced) |
| Accessibility | Alt text, title, not by color alone (direct labels), 3.0:1 non-text contrast for series | Mandatory; non-text contrast Requires manual verification |
| Performance | Up to 30 categories; Top N or group "Other" beyond that | Recommended default |

### B.3.3 Per-visual details

| Visual (`visualTypes` key; PBIR type) | Use when | Do not use when | Min | Recommended | Max practical |
|---|---|---|---|---|---|
| Clustered bar (`clusteredBar`; `clusteredBarChart`) | Compare categories, long labels, ranking | Time trends; part-to-whole | 456 × 300 | 928 × 336 | 1400 × 450 |
| Stacked bar (`stackedBar`; `barChart`) | Totals and a few components, ranked | Comparing components precisely across categories | 456 × 300 | 928 × 336 | 1400 × 450 |
| 100% stacked bar (`hundredStackedBar`; `hundredPercentStackedBarChart`) | Composition share by category | Absolute totals matter | 456 × 300 | 928 × 336 | 1400 × 450 |
| Clustered column (`clusteredColumn`; `clusteredColumnChart`) | Compare few categories or periods side by side | Many categories or long labels | 456 × 300 | 928 × 336 | 1400 × 450 |
| Stacked column (`stackedColumn`; `columnChart`) | Totals over periods with a few components | Many segments | 456 × 300 | 928 × 336 | 1400 × 450 |
| 100% stacked column (`hundredStackedColumn`; `hundredPercentStackedColumnChart`) | Mix shifting over time | Absolute values matter | 456 × 300 | 928 × 336 | 1400 × 450 |

| Visual | Native objects (verified) | Allowed exceptions and notes |
|---|---|---|
| `clusteredBarChart`, `clusteredColumnChart` | `categoryAxis`, `valueAxis`, `labels`, `legend`, `layout` (`clusteredGapSize`, `clusteredGapOverlaps`), `dataPoint`, `plotArea`, `referenceLine`, `zoom`, `general` (`altText`) | A value axis that does not start at 0 needs governance approval; it is a Mandatory rule (see [10-validation-checklist.md](10-validation-checklist.md)) |
| `barChart`, `columnChart`, `hundredPercentStackedBarChart`, `hundredPercentStackedColumnChart` | As above plus `totals`, `ribbonBands` | Same. Stacked totals labels use `totals` if needed |

Common axis properties (verified): `show`, `start`, `end`, `fontSize`, `fontFamily`, `labelColor`, `labelDisplayUnits`, `labelPrecision`, `showAxisTitle`, `titleText`, `titleFontSize`, `gridlineShow`, `gridlineColor`, `gridlineThickness`.

Validation: VZ-001 to VZ-006, CHART-CATAXIS-LABEL-SIZE, CHART-CATAXIS-TITLE-SIZE, CHART-VALAXIS-LABEL-SIZE, CHART-VALAXIS-TITLE-SIZE, CHART-DATALABEL-SIZE, CHART-LEGEND-SIZE, CHART-LEGEND-POSITION, CHART-VALAXIS-GRIDLINE-COLOR, CHART-CATAXIS-INNER-PADDING, CHART-VALAXIS-START, VC-* rules, AC-001, AC-002, CL-001, PF-001.

## B.4 Line, area and combo charts: `line`, `area`, `stackedArea`, `lineColumnCombo`

### B.4.1 Line chart standard

Dimensions use `sizeVariants.barColumnLine` (minimum 456 × 300, standard 928 × 336, large 1400 × 450), tier Recommended default.

| Element | PBIR property | Standard | Rule ID | Tier |
|---|---|---|---|---|
| Axis label sizes | `objects.categoryAxis.fontSize`, `objects.valueAxis.fontSize` | 13 | CHART-CATAXIS-LABEL-SIZE, CHART-VALAXIS-LABEL-SIZE | Mandatory |
| Axis title sizes | `objects.categoryAxis.titleFontSize`, `objects.valueAxis.titleFontSize` | 14 | CHART-CATAXIS-TITLE-SIZE, CHART-VALAXIS-TITLE-SIZE | Mandatory |
| Data labels | `objects.labels.fontSize` | 13 | CHART-DATALABEL-SIZE | Mandatory |
| Legend | `objects.legend.fontSize`, `objects.legend.position` | 13; Top, TopCenter or TopRight | CHART-LEGEND-SIZE, CHART-LEGEND-POSITION | Mandatory (size); Recommended default (position) |
| Gridline color | `objects.valueAxis.gridlineColor` | `#E2E5E9` | CHART-VALAXIS-GRIDLINE-COLOR | Mandatory |
| Value axis start | `objects.valueAxis.start` | The zero-start rule is scoped to bar and column charts only | none | Guidance (not machine-enforced): line charts may use an automatic axis; state it in the subtitle if the axis does not start at zero |

Guidance (not machine-enforced):

- Use for trends over a continuous or ordered axis, usually time. Use the date table, chronological sort and a label such as `MMM yyyy` (see [05-data-formatting.md](05-data-formatting.md)).
- Limit to a small number of lines a reader can follow; use direct labels (`seriesLabels`) or a Top legend. Do not rely on color alone when lines are close.
- Use categorical colors in order; current or highlighted series in `#18354C`. Forecast and reference lines (`forecast`, `referenceLine`) use `#477C9E` or neutral `#64748B`, with a text label.
- Keep markers off unless data points are sparse; use `lineStyles` and `markers` for series separation.
- Combo: bars carry the quantity, the line carries a rate or ratio. The verified combo objects list no secondary-axis object (`y2Axis` exists on line and area charts only), so label units in the chart title or subtitle and use matching formats. Avoid dual axes that suggest a false correlation.
- Area charts encode magnitude by area, so keep the value axis starting at 0; use stacked area for a few components.

### B.4.2 Family standard

| Attribute | Standard | Tier |
|---|---|---|
| Container | Part A unchanged | Mandatory |
| Data labels | 13 pt; label the last point or key points rather than every point | Mandatory (size) |
| Axes | See B.4.1; line and area charts have a `y2Axis` object, combo charts do not (B.4.3) | Mandatory (sizes) |
| Legend | Top; only for several series | Recommended default |
| Gridlines | Horizontal `#E2E5E9`; no vertical gridlines | Mandatory (color) |
| Display units, decimals | Explicit and consistent with the matching cards and tables | Mandatory |
| Conditional formatting | Use series colors, not sign-based coloring | Mandatory |
| Sorting | Chronological by the date or sort-by column; never by value | Recommended default |
| Tooltip | Default tooltip showing all series at the hovered point | Guidance (not machine-enforced) |
| Interactions | Often the source of a filter on cards; confirm card behavior | Guidance (not machine-enforced) |
| Accessibility | Alt text; direct labels; markers or line styles in addition to color | Mandatory; non-text contrast Requires manual verification |
| Performance | Up to 30 categories on a discrete axis; use a continuous date axis for long histories | Recommended default |

### B.4.3 Per-visual details

| Visual (`visualTypes` key; PBIR type) | Use when | Do not use when | Min | Recommended | Max practical |
|---|---|---|---|---|---|
| Line (`line`; `lineChart`) | Trends and comparisons over time | Few categories without order; part-to-whole | 456 × 300 | 928 × 336 | 1400 × 450 |
| Area (`area`; `areaChart`) | Magnitude over time for one series | Many overlapping series | 456 × 300 | 928 × 336 | 1400 × 450 |
| Stacked area (`stackedArea`; `stackedAreaChart`, `hundredPercentStackedAreaChart`) | Cumulative composition over time | Comparing individual components precisely | 456 × 300 | 928 × 336 | 1400 × 450 |
| Line and column combo (`lineColumnCombo`; `lineClusteredColumnComboChart`, `lineStackedColumnComboChart`) | A quantity with a related rate or ratio over time | Two unrelated measures on dual axes | 456 × 300 | 928 × 336 | 1400 × 450 |

| Visual | Native objects (verified) | Allowed exceptions and notes |
|---|---|---|
| `lineChart` | `categoryAxis`, `valueAxis`, `y2Axis`, `labels`, `legend`, `lineStyles`, `markers`, `seriesLabels`, `forecast`, `anomalyDetection`, `referenceLine`, `trend`, `dataPoint`, `zoom`, `general` | Value axis may be automatic (Guidance) |
| `areaChart`, `stackedAreaChart`, `hundredPercentStackedAreaChart` | As `lineChart` without `forecast`, `anomalyDetection`; stacked variants add `totals` | `y2Axis` exists in the verified objects |
| `lineClusteredColumnComboChart`, `lineStackedColumnComboChart` | `categoryAxis`, `valueAxis`, `labels`, `legend`, `lineStyles`, `markers`, `seriesLabels`, `layout`, `referenceLine`, `trend`; stacked combo adds `totals` | The secondary-axis object is not listed for combo charts in the verified metadata; confirm with `formatting list-objects` before setting secondary-axis formatting. Treat unverified secondary axis size properties as Unsupported native property until verified |

Validation: as B.3.3, except CHART-VALAXIS-START and CHART-CATAXIS-INNER-PADDING (bar and column only).

## B.5 Part-to-whole, distribution and flow charts: `pie`, `donut`, `scatter`, `bubble`, `waterfall`, `funnel`, `ribbon`, `treemap`

### B.5.1 Family standard

| Attribute | Standard | Tier |
|---|---|---|
| Container | Part A unchanged | Mandatory |
| Data labels | 13 pt via `objects.labels.fontSize` (see per-visual notes for scatter) | Mandatory (CHART-DATALABEL-SIZE, scoped to `groups.dataLabelTypes`) |
| Axes | Cartesian types (`scatter`, `bubble`, `waterfall`, `ribbon`): label size 13, title size 14 (CHART-CATAXIS/VALAXIS rules). `pie`, `donut`, `funnel`, `treemap` have no axes | Mandatory |
| Legend | Cartesian types: 13 pt, Top. `pie`, `donut`, `treemap`: legend only when labels cannot name segments; use `legend.fontSize` 13 (no rule ID) | Mandatory (cartesian); Guidance (not machine-enforced) otherwise |
| Gridlines | Cartesian types use `#E2E5E9` value-axis gridlines | Mandatory (color) |
| Display units, decimals | Explicit; percent labels `0.0%` | Mandatory |
| Conditional formatting | Categorical colors by category; waterfall increase and decrease are direction, not judgment unless defined; no status color for categories | Mandatory |
| Sorting | Part-to-whole: descending by value; waterfall: in business order (start, steps, end); funnel: by stage order | Recommended default |
| Tooltip | Default tooltip; report-page tooltip for detail | Guidance (not machine-enforced) |
| Interactions | Cross-filter; confirm that a pie or treemap segment filtering is intended | Guidance (not machine-enforced) |
| Accessibility | Alt text; direct labels; non-text contrast 3.0:1 for adjacent segments | Mandatory; non-text contrast Requires manual verification |
| Performance | Few segments for pie and donut; Top N for treemap, scatter point count within 30 categories on a category field | Recommended default |

### B.5.2 Per-visual details

| Visual (`visualTypes` key; PBIR type) | Use when | Do not use when | Min | Recommended | Max practical |
|---|---|---|---|---|---|
| Pie (`pie`; `pieChart`) | Two or three segments summing to a whole | More than a few segments or precise comparison (use bars) | 300 × 300 | 456 × 336 | 700 × 500 |
| Donut (`donut`; `donutChart`) | Share of total with a central total value | More than a few segments; comparing across categories | 300 × 300 | 456 × 336 | 700 × 500 |
| Scatter (`scatter`; `scatterChart`) | Relationship between two measures across entities | Few data points; a ranking | 456 × 336 | 928 × 336 | 1400 × 688 |
| Bubble (`bubble`; `scatterChart`) | Scatter with a third measure in size; a `scatterChart` with the Size role bound (`visualTypes.bubble.note`) | Size differences are not meaningful | 456 × 336 | 928 × 336 | 1400 × 688 |
| Waterfall (`waterfall`; `waterfallChart`) | Bridge from a start value to an end value (for example budget to forecast) | Series that do not sum | 456 × 300 | 928 × 336 | 1400 × 450 |
| Funnel (`funnel`; `funnel`) | Ordered stages with drop-off | Unordered categories | 360 × 300 | 456 × 336 | 928 × 688 |
| Ribbon (`ribbon`; `ribbonChart`) | Rank changes of categories across periods | A single period; a precise value comparison | 600 × 300 | 928 × 336 | 1400 × 450 |
| Treemap (`treemap`; `treemap`) | Part-to-whole with many categories and a hierarchy | Precise comparison; negative values | 456 × 300 | 456 × 336 | 928 × 688 |

| Visual | Native objects (verified) | Allowed exceptions and notes |
|---|---|---|
| `pieChart` | `labels`, `legend`, `slices` (`innerRadiusRatio`, `startAngle`), `dataPoint` | Label and legend sizes are `labels.fontSize` and `legend.fontSize` (13) |
| `donutChart` | `labels`, `legend`, `slices`, `value`, `label`, `centerValue`, `dataPoint` | The centre value uses `value.fontSize`; apply the KPI scale (not above 44) by review |
| `scatterChart` | `categoryAxis`, `valueAxis`, `categoryLabels`, `bubbles`, `legend`, `markers`, `dataPoint`, `referenceLine`, `zoom`; no `labels` object in the verified list | CHART-DATALABEL-SIZE targets `objects.labels`, which this visual does not list. Use `categoryLabels.fontSize` (13) by review; treat `labels` as Unsupported native property for scatter |
| `waterfallChart` | `categoryAxis`, `valueAxis`, `labels`, `legend`, `sentimentColors` (`increaseFill`, `decreaseFill`, `totalFill`, `otherFill`), `breakdown` | Colors must come from the palette (CL-001) |
| `funnel` | `categoryAxis` (`fontSize`), `labels`, `percentBarLabel`, `dataPoint` | `categoryAxis.fontSize` is 13; not covered by a cartesian rule |
| `ribbonChart` | `categoryAxis`, `valueAxis`, `labels`, `legend`, `ribbonBands`, `totals` | Ribbon band colors from the categorical palette |
| `treemap` | `categoryLabels`, `labels`, `legend`, `layout` (`tilingMethod`, `innerPadding`, `outerPadding`), `dataPoint` | Category and data label sizes 13 |

Validation: VZ-001 to VZ-006, CHART-* rules for cartesian members of the family, CHART-DATALABEL-SIZE, VC-* rules, AC-001, AC-002, CL-001, PF-001.

## B.6 Tables and matrices: `table`, `matrix`

### B.6.1 Table and matrix standard

Size (`sizeVariants.tableMatrix.recommendedMinimum`, tier Recommended default): 928 × 280.

| Element | PBIR property | Standard | Rule ID | Tier |
|---|---|---|---|---|
| Table header size | `tableEx` `objects.columnHeaders.fontSize` | 14 (Semibold) | TABLE-HEADER-SIZE | Mandatory |
| Header background | `objects.columnHeaders.backColor` (`tableEx`, `pivotTable`) | `#E9EEF3` | TABLE-HEADER-BACK | Mandatory |
| Table value size | `tableEx` `objects.values.fontSize` | 13 (Regular) | TABLE-VALUES-SIZE | Mandatory |
| Table total size | `tableEx` `objects.total.fontSize` | 14 (Bold) | TABLE-TOTAL-SIZE | Mandatory |
| Alternate row | `objects.values.backColorSecondary` (`tableEx`, `pivotTable`) | `#F5F6F8` | TABLE-ALT-ROW | Mandatory |
| Vertical gridlines | `objects.grid.gridVertical` | false (off) | TABLE-GRID-VERTICAL-OFF | Mandatory |
| Horizontal gridline color | `objects.grid.gridHorizontalColor` | `#E2E5E9` | TABLE-GRID-HORIZONTAL-COLOR | Mandatory |
| Row padding | `objects.grid.rowPadding` | 8 | TABLE-ROW-PADDING | Recommended default (severity info) |
| Matrix row header size | `pivotTable` `objects.rowHeaders.fontSize` | 14 (Semibold) | MATRIX-ROWHEADER-SIZE | Mandatory |
| Matrix column header size | `pivotTable` `objects.columnHeaders.fontSize` | 14 (Semibold) | MATRIX-COLHEADER-SIZE | Mandatory |
| Matrix value size | `pivotTable` `objects.values.fontSize` | 13 (Regular) | MATRIX-VALUES-SIZE | Mandatory |
| Matrix total size | `pivotTable` `objects.total.fontSize` | 14 (Bold) | MATRIX-TOTAL-SIZE | Mandatory |
| Header wrap | `objects.columnHeaders.wordWrap` | On | none | Mandatory (`typography.wordWrap.tableHeaders`) |
| Value wrap | `objects.values.wordWrap` | Off; truncate with ellipsis | none | Mandatory (`typography.wordWrap.tableValues`); ellipsis Requires manual verification |
| Alignment | `objects.columnHeaders.alignment`, `columnFormatting.alignment` | Text and dates left; numbers right; header alignment matches its column | none | Recommended default (`typography.alignment`) |

Guidance (not machine-enforced):

- Use a table for precise lookup and export; a matrix for two-dimensional comparison and hierarchies. Choose a chart when a pattern, not a value, is the message.
- Show only the columns the audience needs. Group related columns, keep identifiers as text, and order columns as business reading order (identifier, name, then measures).
- Numbers come from the model's format strings; do not use per-column custom formats that override the model. Use `columnFormatting` for data bars, background or font color driven by a measure (palette or status colors, never sign alone). Set `labelDisplayUnits` explicitly.
- Totals are shown and use the 14 Bold style; set `pivotTable.columnTotal.fontSize` and `pivotTable.subTotals.fontSize` to 14 as well (verified properties without a rule ID).
- Default sort by a business column, not insertion order. Give users sort via column headers.
- At 8 px row padding and 13 pt text the row height is about 33 px (approximate), so the recommended 336 px height shows about nine rows below a header; use a taller visual (up to 848) or paging for more rows.
- Freeze or keep headers visible where rows scroll; do not paginate with extra slicers.

### B.6.2 Family standard

| Attribute | Standard | Tier |
|---|---|---|
| Container | Part A unchanged | Mandatory |
| Data labels, legend | Not applicable | n/a |
| Axes, gridlines | Not applicable to axes. Grid: horizontal `#E2E5E9` lines, vertical off | Mandatory |
| Display units, decimals | From the model format string per column; same precision per metric as in charts | Mandatory |
| Conditional formatting | Measure-driven; palette or status colors; with text or icon | Mandatory |
| Sorting | A default sort on a business key; fiscal periods through a numeric sort-by column | Recommended default |
| Tooltip | Report-page tooltip for row detail | Guidance (not machine-enforced) |
| Interactions | Row selection cross-filters other visuals; confirm intent | Guidance (not machine-enforced) |
| Accessibility | Alt text; header row; use `objects.accessibility.altTextColumns` where an identifier column names the row (verified property on both visuals) | Mandatory (alt text); the rest Requires manual verification |
| Performance | No more than needed columns; avoid high-cardinality row fields without filters | Recommended default |

### B.6.3 Per-visual details

| Visual (`visualTypes` key; PBIR type) | Use when | Do not use when | Min | Recommended | Max practical |
|---|---|---|---|---|---|
| Table (`table`; `tableEx`) | Detail rows, exact values, export | Showing a trend or pattern | 928 × 280 | 1872 × 336 | 1872 × 848 |
| Matrix (`matrix`; `pivotTable`) | Two-dimensional breakdown, hierarchies, subtotals | Flat lists without grouping | 928 × 280 | 1872 × 336 | 1872 × 848 |

| Visual | Native objects (verified) | Allowed exceptions and notes |
|---|---|---|
| `tableEx` | `columnHeaders`, `values`, `total`, `grid`, `columnFormatting`, `columnWidth`, `sparklines`, `accessibility`, `general` | Sparklines and data bars are allowed when colors come from the palette |
| `pivotTable` | `columnHeaders`, `rowHeaders`, `values`, `total`, `columnTotal`, `subTotals`, `grid`, `columnFormatting`, `columnWidth`, `blankRows`, `sparklines`, `accessibility`, `general` | Same |

Validation: VZ-001 to VZ-006, TABLE-* and MATRIX-* rules, VC-* rules, AC-001, AC-002, CL-001, CL-002, PF-001.

## B.7 Gauge, map and analytical visuals: `gauge`, `map`, `decompositionTree`, `keyInfluencers`

### B.7.1 Family standard

| Attribute | Standard | Tier |
|---|---|---|
| Container | Part A unchanged | Mandatory |
| Data labels | 13 pt where a labels object exists (`gauge.labels`, `azureMap.labels` without a size property) | Mandatory where the property exists; otherwise Unsupported native property |
| Axes, gridlines | Not applicable (gauge scale uses `axis`: `min`, `max`, `target`) | n/a |
| Legend | `azureMap.legend.fontSize` 13; Top | Guidance (not machine-enforced) |
| Display units, decimals | Explicit; same as the matching cards | Mandatory |
| Conditional formatting | Gauge `dataPoint.fill`, `dataPoint.target`; map `dataPoint`; palette or status colors by business meaning | Mandatory |
| Sorting | Not applicable (decomposition tree sorts by the chosen analysis) | n/a |
| Tooltip | Default tooltip; map tooltips carry location and value | Guidance (not machine-enforced) |
| Interactions | Map and tree filter others; confirm intent | Guidance (not machine-enforced) |
| Accessibility | Alt text; provide the same values in a table or card because maps and trees are hard for screen readers | Mandatory (alt text); the rest Requires manual verification |
| Performance | Limit map points; decomposition tree and key influencers are heavy, use one per page | Recommended default |

### B.7.2 Per-visual details

| Visual (`visualTypes` key; PBIR type) | Use when | Do not use when | Min | Recommended | Max practical |
|---|---|---|---|---|---|
| Gauge (`gauge`; `gauge`) | One value against a target or range | Several metrics (use cards); trend analysis | 300 × 200 | 360 × 240 | 456 × 336 |
| Map and Azure Maps (`map`; `azureMap`) | Geographic location is the message | Location is only a label (use a bar chart) | 456 × 336 | 928 × 336 | 1872 × 688 |
| Decomposition tree (`decompositionTree`; `decompositionTreeVisual`) | Ad hoc drill into drivers of one measure | Fixed reporting views | 928 × 400 | 1872 × 688 | 1872 × 848 |
| Key influencers (`keyInfluencers`; `keyDriversVisual`) | Explore what drives a metric | Small data sets; executive summary pages | 928 × 400 | 928 × 688 | 1872 × 848 |

| Visual | Native objects (verified) | Allowed exceptions and notes |
|---|---|---|
| `gauge` | `axis`, `calloutValue`, `target`, `labels`, `dataPoint`, `general` | `calloutValue` has no `fontSize` property: Unsupported native property. `target.fontSize` and `labels.fontSize` exist (13) |
| `azureMap` | `legend`, `labels` (`show`, `color`, `labelDisplayUnits`, `labelPrecision`), `categoryLabels` (`fontSize`), `bubbleLayer`, `filledMap`, `heatMapLayer`, `mapControls`, `dataPoint` | Legacy `map` and `filledMap` are deprecated in favor of `azureMap` (`visualTypes.map.note`). `azureMap.labels` has no `fontSize`: Unsupported native property; set `categoryLabels.fontSize` to 13 |
| `decompositionTreeVisual` | `dataLabels` (`dataLabelFontSize`), `levelHeader` (`levelTitleFontSize`, `levelSubtitleFontSize`), `tree`, `analysis`, `categoryLabels`, `dataBars`, `insights` | Apply 13 to `dataLabelFontSize` and 14 to `levelTitleFontSize` by review (no rule ID). Accent color from the palette |
| `keyDriversVisual` | `keyInfluencersVisual` (colors, `fontColor`), `keyDriversDrillVisual` (colors), `keyDrivers` | No font size property in the verified objects: Unsupported native property. Use the registered theme and set colors from the palette |

Validation: VZ-001 to VZ-006, VC-* rules, AC-001, AC-002, CL-001, CL-002, PF-001. CHART-* rules do not apply (not in `groups.cartesianCharts`).

## B.8 Chrome visuals: `textBox`, `shape`, `image`, `button`, `pageNavigator`, `bookmarkNavigator`

### B.8.1 Family standard

| Attribute | Standard | Tier |
|---|---|---|
| Container | No visual title required (`groups.decorativeAllowedWithoutTitle`). Border, radius and shadow only on card-like panels; shadow off | Allowed exception |
| Data labels, axes, legend, gridlines | Not applicable | n/a |
| Display units, decimals | Not applicable. A text box that shows a value uses a model measure and format | Mandatory when a measure is shown |
| Conditional formatting | Not applicable. Button states use `colors.states` | Mandatory |
| Sorting | Not applicable | n/a |
| Tooltip | Buttons may show a text tooltip describing the action | Guidance (not machine-enforced) |
| Interactions | Buttons and navigators drive page and bookmark navigation; see [11-navigation-and-interactions.md](11-navigation-and-interactions.md) | Recommended default |
| Accessibility | Buttons and images that convey meaning need alt text; decorative shapes need none. Text keeps contrast 4.5:1 | Mandatory (contrast); alt text on meaningful items |
| Performance | Excluded from visuals-per-page counts (`performance.note`) | n/a |
| Overlap | May overlap other visuals: `shape`, `basicShape`, `image`, `textbox` are in `groups.overlapAllowedTypes`. Buttons and navigators are not | Allowed exception (VZ-003) |

### B.8.2 Per-visual details

| Visual (`visualTypes` key; PBIR type) | Use when | Do not use when | Min | Recommended | Max practical |
|---|---|---|---|---|---|
| Text box (`textBox`; `textbox`) | Page title, section heading, footer, notes | Anything a visual title or subtitle can say | 100 × 32 | 456 × 48 | 1872 × 160 |
| Shapes (`shape`, `basicShape`; `shape`, `basicShape`) | Header and footer fills, grouping panels, dividers | Decoration without purpose | 8 × 8 | 456 × 336 | 1920 × 1080 |
| Images (`image`; `image`) | Logo, brand marks (header logo slot is 160 × 40) | Charts as pictures; text as images | 24 × 24 | 160 × 40 | 456 × 336 |
| Buttons (`button`; `actionButton`) | Reset, bookmark and drill actions | Navigation that a page navigator handles | 100 × 32 | 160 × 40 | 240 × 48 |
| Page navigator (`pageNavigator`; `pageNavigator`) | Page tabs in the navigation slot | Many pages with long names | 400 × 32 | 796 × 40 | 1872 × 48 |
| Bookmark navigator (`bookmarkNavigator`; `bookmarkNavigator`) | Switch between views on one page | Page-level navigation | 400 × 32 | 796 × 40 | 1872 × 48 |

| Visual | Native objects (verified) | Allowed exceptions and notes |
|---|---|---|
| `textbox` | `text` (`fontSize`, `fontFamily`, `color`), `values`, `general` | Text styles follow the scale: report title 32, page title 26, section heading 22, footer 11. Rich text runs may override; confirm in Desktop (Requires manual verification) |
| `shape` | `fill`, `outline`, `shadow`, `text`, `shape`, `rotation`, `glow` | Fill from the palette; shadow off. Full-bleed only for header and footer |
| `basicShape` | `fill`, `line`, `rotation`, `general` | Same |
| `image` | `image` (`sourceType`, `fit`, `altText`, `cornerRadius`), `imageScaling`, `general` | Logo size 160 × 40 in the header slot |
| `actionButton` | `fill`, `outline`, `text` (`fontSize`, `fontFamily`, `fontColor`), `icon`, `shape`, per-state selectors (`default`, `hover`, `selected`, `disabled`) | Text 14 Semibold (`navigationButtons`); hover is Requires manual verification |
| `pageNavigator` | `fill`, `outline`, `text`, `pages` (`showHiddenPages`, `showTooltipPages`, `showByDefault`, `showPage`), `layout`, per-state selectors | Text 14 Semibold; hide tooltip pages from the list. Navigation slot `796 × 40` |
| `bookmarkNavigator` | `fill`, `outline`, `text`, `bookmarks`, `layout`, per-state selectors | Same as page navigator |

Validation: VZ-001 to VZ-003 and VZ-006; VZ-003 allows shapes, images and text boxes to overlap. CL-001, CL-002, AC-001 on meaningful items.

## B.9 Tooltip page: `tooltipPage`

A tooltip is a page, not a visual (`visualTypes.tooltipPage.note`). Its PBIR visual type list is empty.

| Attribute | Standard | Config path | Tier |
|---|---|---|---|
| Page size | 320 × 240 minimum and recommended; 480 × 360 maximum | `visualTypes.tooltipPage`, `canvas.specialPurposePages.tooltip` | Allowed exception to the 1920 × 1080 rule |
| Use when | A few detail values or a small chart behind a hovered mark | Navigation or dense tables | Guidance (not machine-enforced) |
| Content | One title and 2 to 4 values or one small chart, formatted from the scale: title 16 Semibold, values 13 Regular (`tooltipTitle`, `tooltipValues`) | `typography.components` | Mandatory (scale); default-tooltip sizes are Unsupported native property (see [02-typography.md](02-typography.md)) |
| Container and background | Use `#FFFFFF` and the standard border, radius and no shadow where the tooltip page exposes them | `surfaces.*` | Guidance (not machine-enforced) |
| Title, subtitle, legend, axes | Keep minimal; the hovered context is already known. A tooltip visual still has a title if it is a data visual (AC-002) | `accessibility.requireVisualTitles` | Mandatory |
| Padding | 16 px inside the page where space allows | `layout.internalVisualPadding` | Requires manual verification |
| Interactions | Hover only; not clickable; do not list in page navigation | `pageNavigator.pages.showTooltipPages` | Guidance (not machine-enforced) |
| Performance | Fewer visuals than a normal page; tooltip queries run on every hover | `performance.*` | Recommended default |

Validation: the page size is exempt from PG-001 and PG-002 under the tooltip rule; record the page and let the validator decide how it reports it. VZ-001 to VZ-003 still describe good practice; the 12-column grid does not apply.

## Coverage index: all 41 `visualTypes` keys

| Section | `visualTypes` keys |
|---|---|
| B.1 Cards | `newCard`, `classicCard`, `multiRowCard`, `kpi` |
| B.2 Slicers | `slicerDropdown`, `slicerList`, `slicerButton`, `slicerDateRange`, `slicerRelativeDate`, `slicerNumericRange` |
| B.3 Bar and column | `clusteredBar`, `stackedBar`, `hundredStackedBar`, `clusteredColumn`, `stackedColumn`, `hundredStackedColumn` |
| B.4 Line, area, combo | `line`, `area`, `stackedArea`, `lineColumnCombo` |
| B.5 Part-to-whole and relationship | `pie`, `donut`, `scatter`, `bubble`, `waterfall`, `funnel`, `ribbon`, `treemap` |
| B.6 Tables | `table`, `matrix` |
| B.7 Gauge, map, analytical | `gauge`, `map`, `decompositionTree`, `keyInfluencers` |
| B.8 Chrome | `textBox`, `shape`, `image`, `button`, `pageNavigator`, `bookmarkNavigator` |
| B.9 Tooltip page | `tooltipPage` |

That is 4 + 6 + 6 + 4 + 8 + 2 + 4 + 6 + 1 = 41 keys, matching the count in `visualTypes`.

---

## Validation

| Check ID | What it verifies | Tier |
|---|---|---|
| VZ-001 | Visual inside canvas | Mandatory |
| VZ-002 | Visual inside margins and zones | Mandatory (`layout.tier`) |
| VZ-003 | No overlap except `groups.overlapAllowedTypes` | Mandatory (`layout.tier`) |
| VZ-004 | Grid alignment within `layout.gridSnapTolerance` | Mandatory (`layout.tier`); tolerance Recommended default |
| VZ-005 | Spacing 16 within `layout.spacingTolerance` | Mandatory (`layout.tier`); tolerance Recommended default |
| VZ-006 | Visual meets `visualTypes.<key>.min` | Recommended default |
| VZ-007 | KPI cards in a row have equal height | Mandatory |
| VZ-008 | Slicer matches a `sizeVariants.slicer` variant | Recommended default |
| TY-* | Font sizes and families: VC-TITLE-FONT-SIZE, VC-TITLE-FONT-FAMILY, VC-SUBTITLE-FONT-SIZE, CARD-VALUE-SIZE, CARD-VALUE-FONT, CARD-LABEL-SIZE, CARD-REFLABEL-VALUE-SIZE, CARD-REFLABEL-TITLE-SIZE, CARD-REFLABEL-DETAIL-SIZE, SLICER-HEADER-SIZE, SLICER-HEADER-FONT, SLICER-ITEMS-SIZE, SLICER-ITEMS-FONT, CHART-CATAXIS-LABEL-SIZE, CHART-CATAXIS-TITLE-SIZE, CHART-VALAXIS-LABEL-SIZE, CHART-VALAXIS-TITLE-SIZE, CHART-DATALABEL-SIZE, CHART-LEGEND-SIZE, TABLE-HEADER-SIZE, TABLE-VALUES-SIZE, TABLE-TOTAL-SIZE, MATRIX-ROWHEADER-SIZE, MATRIX-COLHEADER-SIZE, MATRIX-VALUES-SIZE, MATRIX-TOTAL-SIZE | Mandatory |
| Container and surface rules | VC-BORDER-RADIUS, VC-BORDER-WIDTH, VC-BORDER-COLOR, VC-BACKGROUND-COLOR, VC-SHADOW-OFF, CHART-VALAXIS-GRIDLINE-COLOR, CHART-VALAXIS-START, TABLE-HEADER-BACK, TABLE-ALT-ROW, TABLE-GRID-VERTICAL-OFF, TABLE-GRID-HORIZONTAL-COLOR | Mandatory |
| Recommended rules | CHART-CATAXIS-INNER-PADDING, CHART-LEGEND-POSITION, TABLE-ROW-PADDING | Recommended default (severity info) |
| CL-001, CL-002 | Colors in the approved palette; text contrast | Mandatory |
| AC-001, AC-002 | Alt text and visual title on data visuals | Mandatory |
| PF-001 | Visuals per page: target 15, hard limit 25 | Recommended default |
| TH-001 | Enterprise theme registered | Tier set by the script; config gives no tier |
| SC-001 | PBIR schema validation with `powerbi-report-author validate` | Tier set by the script; config gives no tier |

Not checked automatically (Requires manual verification): internal padding of 16, hover colors, Semibold and Bold rendering. Unsupported native properties: bar corner radius 2 to 4 px and bar occupancy 60 to 75 percent.

## Do not

- Do not leave a data visual without a title or alt text.
- Do not use a visual title other than 18 pt Semibold or a subtitle other than 14 pt Regular.
- Do not enable drop shadows; do not change the border color, width (1) or radius (8) per visual.
- Do not start a bar or column value axis above zero or truncate it.
- Do not shrink fonts to fit a visual; resize the visual, widen its span, or reduce content.
- Do not make cards in the same row different heights.
- Do not use 3D, gradients, decorative fills or pie charts with many segments.
- Do not color by sign; use a status measure and pair color with an icon or text.
- Do not use more than 30 categories in one chart or more than 25 visuals on a page.
- Do not use Auto display units where values are compared across visuals, or different precision for the same metric.
- Do not set a property you have not verified with `powerbi-report-author formatting describe-object`; if it is not supported, treat it as an Unsupported native property.
- Do not use legacy `card`, `map` or `filledMap` for new work.
- Do not preset slicer selections without a business requirement.
