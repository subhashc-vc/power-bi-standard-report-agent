# 01 - Page Layout Standards

## Purpose

Defines one canvas, one grid and one set of zones so every report page looks and behaves the same, is readable on common laptop screens, and can be checked automatically from PBIR files. This document explains the values in the config; it never redefines them. If a number here ever disagrees with the JSON, the JSON wins.

## Config source

| Topic | JSON path |
|---|---|
| Canvas type, size, aspect ratio, display option | `config/design-tokens.json` -> `canvas.*` |
| Special-purpose pages (tooltip, mobile) | `canvas.specialPurposePages.*` |
| Margins, spacing, padding, grid, tolerances | `layout.*` |
| Derived column and zone geometry | `layout.derived.*`, `layout.zones.*` |
| Header and footer slots | `layout.headerSlots.*`, `layout.footerSlots.*` |
| Page and visual surfaces | `surfaces.*` |
| Visual sizes and variants | `config/visual-standards.json` -> `sizeVariants.*`, `visualTypes.*` |
| Visuals-per-page targets | `performance.*` |
| Required laptop resolutions | `accessibility.requiredLaptopResolutions` |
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

`canvas.tier` and `layout.tier` are `mandatory`. `layout.tolerancesTier` is `recommended`.

---

## 1. Canvas

| Rule | Config path | Value | Tier |
|---|---|---|---|
| Canvas type | `canvas.canvasType` | `Custom` | Mandatory |
| Width (px) | `canvas.width` | 1920 | Mandatory |
| Height (px) | `canvas.height` | 1080 | Mandatory |
| Aspect ratio | `canvas.aspectRatio` | 16:9 | Mandatory |
| Page display option | `canvas.pbirDisplayOption` | `FitToPage` | Recommended default (`canvas.pbirDisplayOptionTier`) |
| Page background | `surfaces.pageBackground` | `#F5F6F8` | Mandatory |

PBIR fields (`page.json`): `width`, `height`, `displayOption`. The page background is set in the page formatting of `page.json`, not with a full-canvas shape.

All pixel values in this document are Power BI report canvas pixels.

## 2. Spacing tokens

| Token | Config path | Value (px) | Tier |
|---|---|---|---|
| Outer margin (left, right, and between zones and page edge) | `layout.outerMargin` | 24 | Mandatory |
| Horizontal spacing between visuals | `layout.horizontalSpacing` | 16 | Mandatory |
| Vertical spacing between visuals | `layout.verticalSpacing` | 16 | Mandatory |
| Internal visual padding | `layout.internalVisualPadding` | 16 | Mandatory; applying it is Requires manual verification (`unsupportedNativeTargets`) because some visuals add inner padding of their own |
| Grid columns | `layout.gridColumns` | 12 | Mandatory |
| Grid snap tolerance | `layout.gridSnapTolerance` | 1.5 | Recommended default (`layout.tolerancesTier`) |
| Spacing tolerance | `layout.spacingTolerance` | 1.0 | Recommended default (`layout.tolerancesTier`) |

Internal visual padding is applied through the `padding` visual container object (`visualContainerObjects.padding.top|bottom|left|right`, verified with `formatting describe-object`). See [04-visual-formatting.md](04-visual-formatting.md).

## 3. The 12-column grid

The content area is 1872 px wide (`layout.derived.contentWidth`), starting at `layout.derived.contentLeft` (24) and ending at `layout.derived.contentRight` (1896). Column width is `layout.derived.columnWidth` (141.3333), derived as `(contentWidth - 11 * horizontalSpacing) / 12`. A span of *n* columns is `n * columnWidth + (n - 1) * horizontalSpacing`.

### 3.1 Column span widths (`layout.derived.columnSpanWidths`)

| Span (columns) | Width (px) | Typical use |
|---|---|---|
| 1 | 141.33 | Narrow slicer, icon column |
| 2 | 298.67 | Slicer (close to the 300 px medium slicer), compact KPI card |
| 3 | 456 | KPI card (large width), small chart, matches the `barColumnLine.minimum` width |
| 4 | 613.33 | Third-width chart |
| 5 | 770.67 | Chart with supporting visual |
| 6 | 928 | Half-width chart (`barColumnLine.standard` width) |
| 7 | 1085.33 | Dominant chart beside a narrow visual |
| 8 | 1242.67 | Two-thirds-width chart |
| 9 | 1400 | Wide chart (`barColumnLine.large` width) |
| 10 | 1557.33 | Wide table or chart beside a narrow visual |
| 11 | 1714.67 | Near full width |
| 12 | 1872 | Full width (table, matrix, decomposition tree) |

The "Typical use" column is Guidance (not machine-enforced).

### 3.2 Column left edges (derived, informational)

Left edge of column *n* = `24 + (n - 1) * (141.3333 + 16)`. Use these as snap targets for `position.x`.

| Column | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Left x | 24 | 181.33 | 338.67 | 496 | 653.33 | 810.67 | 968 | 1125.33 | 1282.67 | 1440 | 1597.33 | 1754.67 |
| Right x | 165.33 | 322.67 | 480 | 637.33 | 794.67 | 952 | 1109.33 | 1266.67 | 1424 | 1581.33 | 1738.67 | 1896 |

Guidance (not machine-enforced): store coordinates to at most two decimals so the rounding error stays far below `layout.gridSnapTolerance`.

### 3.3 Alignment and snapping

| Rule | Detail | Tier | Check |
|---|---|---|---|
| Left edge on a column | `position.x` equals a column left edge within `layout.gridSnapTolerance` (1.5 px) | Mandatory (`layout.tier`); tolerance is Recommended default | VZ-004 |
| Right edge on a column | For visuals that span whole columns, `x + width` equals a column right edge within 1.5 px | Mandatory (`layout.tier`); tolerance is Recommended default | VZ-004 |
| Equal spacing | Gap between neighbouring visuals equals `layout.horizontalSpacing` (16) horizontally and `layout.verticalSpacing` (16) vertically, within `layout.spacingTolerance` (1.0 px) | Mandatory (`layout.tier`); tolerance is Recommended default | VZ-005 |
| Aligned rows | Visuals in one row share the same `y` and the same `height` (cards: see section 6) | Guidance (not machine-enforced) except cards (VZ-007) | VZ-007 |
| Slicer widths | Slicer widths follow `sizeVariants.slicer` (220, 300, 360, 400); the left edge still snaps to a column. A 300 px slicer matches the span-2 width (298.67) within tolerance. | Recommended default | VZ-008 |

## 4. Zones

All zone geometry comes from `layout.zones` and `layout.derived`.

| Zone | y | Height | Bottom | Config path | Notes |
|---|---|---|---|---|---|
| Header | 0 | 72 | 72 | `layout.zones.header` | `fullBleedAllowed: true`: a background shape may span the full 1920 px width (Allowed exception to the 24 px margin) |
| Slicer band | 88 | 80 | 168 | `layout.zones.slicerBand` | Primary slicers, reset control |
| Content | 184 | 848 | 1032 | `layout.zones.content` | All data visuals. Left 24, right 1896 |
| Footer | 1048 | 32 | 1080 | `layout.zones.footer` | `fullBleedAllowed: true` for a background shape |

Vertical gaps between zones are the 16 px vertical spacing: 72 to 88, 168 to 184, 1032 to 1048.

| Rule | Tier | Check |
|---|---|---|
| Every visual lies fully inside the 1920 x 1080 canvas (`x >= 0`, `y >= 0`, `x + width <= 1920`, `y + height <= 1080`) | Mandatory | VZ-001 |
| Content visuals lie inside the left/right margins (`x >= 24`, `x + width <= 1896`) and inside their zone vertically | Mandatory (`layout.tier`) | VZ-002 |
| Only background shapes, header and footer fills may be full-bleed, and only inside the header and footer zones | Allowed exception | VZ-002 |
| Do not place data visuals in the header or footer zone, or in the gaps between zones | Mandatory | VZ-002 |
| No unintended overlaps between visuals; only `groups.overlapAllowedTypes` (`shape`, `basicShape`, `image`, `textbox`) may overlap | Mandatory | VZ-003 |
| Minimum size per visual type from `visualTypes.<type>.min` | Recommended default | VZ-006 |

## 5. Header and footer slots

Slots are fixed rectangles (`layout.headerSlots`, `layout.footerSlots`). Fill only the slots the page needs; unused slots stay empty rather than being reused for other content.

| Slot | Config path | x | y | Width | Height | Right edge | Typography (`typography.components.*`) |
|---|---|---|---|---|---|---|---|
| Logo | `layout.headerSlots.logo` | 24 | 16 | 160 | 40 | 184 | n/a (image; see `visualTypes.image`) |
| Page title | `layout.headerSlots.pageTitle` | 200 | 12 | 884 | 48 | 1084 | `pageTitle`: 26, Semibold |
| Page navigation | `layout.headerSlots.pageNavigation` | 1100 | 16 | 796 | 40 | 1896 | `navigationButtons`: 14, Semibold |
| Footer text | `layout.footerSlots.footerText` | 24 | 1048 | 1200 | 32 | 1224 | `footer`: 11, Regular |
| Last refresh | `layout.footerSlots.lastRefresh` | 1296 | 1048 | 600 | 32 | 1896 | `lastRefresh`: 11, Regular |

All slot rules are Mandatory (`layout.tier`) for position and size; tolerance checks follow section 3.3.

- **Page titles**: one title per page in the page title slot. Keep it short enough for 884 px at 26 pt Semibold; do not shrink the font (see [02-typography.md](02-typography.md)). Use the same title in the page name list so navigation and title agree. Page titles are Recommended default.
- **Subtitles**: the config defines a subtitle size only for visuals (`typography.components.visualSubtitle`, 14 Regular). It defines no page subtitle slot. Guidance (not machine-enforced): carry page context in the page title text or visual subtitles; if a page-level text box is unavoidable it is a content-zone element and consumes content height.
- **Navigation**: page navigator or buttons live in the navigation slot and appear on the same position on every page. Behavior is covered in [11-navigation-and-interactions.md](11-navigation-and-interactions.md).
- **Last refresh**: shown in the last refresh slot, sourced from a model measure or a refresh-timestamp column in `dd MMM yyyy HH:mm` (`formats.dateTime`, see [05-data-formatting.md](05-data-formatting.md)). Guidance (not machine-enforced): right-align the text inside the slot so the timestamp ends at the right margin. Whether the value is correct is Requires manual verification.
- **Footer text**: source, confidentiality or disclaimer text. Keep to one line at 11 pt; the 11 pt floor is `typography.minimumFontSizeAnyText`.

## 6. Vertical rhythm and row heights

Row heights that tile the 848 px content area (`layout.derived.note`):

`144 (KPI) + 16 + 336 + 16 + 336 = 848`

| Row | Height | Source |
|---|---|---|
| KPI row | 144 | `sizeVariants.kpiCard.defaultHeight` |
| Chart or table row | 336 | `sizeVariants.barColumnLine.standard.height`; `visualTypes.table.recommended` |

| Rule | Tier | Check |
|---|---|---|
| All cards in one row have the same height (`sizeVariants.kpiCard.equalHeightWithinRow: true`) | Mandatory | VZ-007 |
| Row height 144 for the KPI row | Mandatory (`kpiCard.tier`) | VZ-007 |
| Chart and table rows may use any height from the visual's min to max practical in `visualTypes`, provided rows still tile with 16 px gaps and end at y = 1032 | Recommended default | VZ-005, VZ-006 |

Guidance (not machine-enforced): a page without a KPI row can use two rows of 416 px (`(848 - 16) / 2`), which stays below the 450 px maximum practical height of bar, column and line charts.

## 7. Worked layout example

A page with four KPI cards, two charts and one table. Every value tiles exactly: the KPI row ends at 328, the gap runs to 344, the chart row ends at 680, the gap runs to 696, and the table ends at 1032.

### 7.1 Content area

| Visual | Type | x | y | Width | Height | Columns | Right edge | Bottom |
|---|---|---|---|---|---|---|---|---|
| KPI 1 | `cardVisual` | 24 | 184 | 456 | 144 | 1-3 | 480 | 328 |
| KPI 2 | `cardVisual` | 496 | 184 | 456 | 144 | 4-6 | 952 | 328 |
| KPI 3 | `cardVisual` | 968 | 184 | 456 | 144 | 7-9 | 1424 | 328 |
| KPI 4 | `cardVisual` | 1440 | 184 | 456 | 144 | 10-12 | 1896 | 328 |
| Chart A | `clusteredColumnChart` | 24 | 344 | 928 | 336 | 1-6 | 952 | 680 |
| Chart B | `lineChart` | 968 | 344 | 928 | 336 | 7-12 | 1896 | 680 |
| Table | `tableEx` | 24 | 696 | 1872 | 336 | 1-12 | 1896 | 1032 |

Alternative third row (same y and height): three charts of span 4 at x = 24, 653.33 and 1282.67, each 613.33 wide, right edges 637.33, 1266.67 and 1896.

The KPI widths follow the grid span (456, which equals the `kpiCard.large` width); the row height follows the mandatory 144 default. Variant heights are design targets (see [04-visual-formatting.md](04-visual-formatting.md)); the equal-height rule is what the validator enforces.

### 7.2 Slicer band, header and footer

| Element | Type | x | y | Width | Height | z (Guidance) |
|---|---|---|---|---|---|---|
| Header background | `shape` | 0 | 0 | 1920 | 72 | 0 |
| Footer background | `shape` | 0 | 1048 | 1920 | 32 | 1000 |
| Logo | `image` | 24 | 16 | 160 | 40 | 2000 |
| Page title | `textbox` | 200 | 12 | 884 | 48 | 3000 |
| Footer text | `textbox` | 24 | 1048 | 1200 | 32 | 4000 |
| Last refresh | `textbox` | 1296 | 1048 | 600 | 32 | 5000 |
| Slicer 1 | `slicer` | 24 | 88 | 298.67 | 80 | 6000 |
| Slicer 2 | `slicer` | 338.67 | 88 | 298.67 | 80 | 7000 |
| Slicer 3 | `slicer` | 653.33 | 88 | 298.67 | 80 | 8000 |
| Date range slicer | `slicer` | 968 | 88 | 400 | 80 | 9000 |
| Reset button | `actionButton` | 1736 | 108 | 160 | 40 | 10000 |
| KPI 1-4 | `cardVisual` | see 7.1 | | | | 11000 to 14000 |
| Chart A, Chart B, Table | see 7.1 | | | | | 15000 to 17000 |
| Page navigator | `pageNavigator` | 1100 | 16 | 796 | 40 | 18000 |

Slicer widths use the 300 px medium variant as the span-2 width (298.67) and the 400 px date range variant (`sizeVariants.slicer.dateRange`). Reset button size is the `visualTypes.button` recommended 160 x 40; centring it vertically in the band (y = 108) and right-aligning it to x = 1896 is Guidance (not machine-enforced). The z column is also Guidance (see section 9).

### 7.3 PBIR shape

```json
{
  "position": { "x": 24, "y": 344, "z": 15000, "height": 336, "width": 928, "tabOrder": 15000 }
}
```

`page.json` carries `width: 1920`, `height: 1080`, `displayOption: "FitToPage"`.

## 8. Visual grouping

Guidance (not machine-enforced) unless noted.

- Group a visual with its own title, subtitle, info icon or background shape only when they must move together. Grouped children keep the same grid rules, and the group bounds count as one element for VZ-001 to VZ-003.
- Group KPI cards in a row only to move them together; do not group data visuals from different zones.
- Place related visuals adjacent (same row or stacked in the same columns) and separate unrelated blocks with the standard 16 px gap; do not invent bigger gaps, because uneven spacing fails VZ-005.
- Use a section heading (`typography.components.sectionHeading`: 22, Semibold) inside the content area only when a page has distinct blocks; the heading text box consumes content height.

## 9. Z-order and layering

| Layer (lowest to highest) | Contents | Tier |
|---|---|---|
| 1 | Background shapes and full-bleed header and footer fills | Recommended default |
| 2 | Header and footer text, logo | Recommended default |
| 3 | Slicers | Recommended default |
| 4 | Data visuals (cards, charts, tables) | Recommended default |
| 5 | Navigation (page navigator, buttons) | Recommended default |
| 6 | Tooltips, pop-ups, overlays | Recommended default |

The numeric z step is Guidance (not machine-enforced): use a unique `position.z` for each visual and increase it in steps of 1000 in the order above, then reading order inside a layer. Steps leave room to insert a visual without renumbering. The worked example in 7.2 uses a simplified top-to-bottom order because nothing overlaps; the layer order matters as soon as shapes sit behind visuals.

`position.tabOrder` should follow reading order: page title, navigation, slicers, reset control, KPI row, then charts and tables left to right, top to bottom, then footer. Tab order and screen-reader behavior are Requires manual verification (`accessibility.tierNotes`).

## 10. Filter panel placement

| Rule | Tier |
|---|---|
| Primary slicers live in the slicer band (y = 88, height 80, `layout.zones.slicerBand`). | Mandatory (zone) |
| Slicer sizes follow `sizeVariants.slicer` (heights fixed at 80). List slicers (`visualTypes.slicerList`, 160 to 688 px high) do not fit the band and belong in the content area on the grid. | Recommended default |
| A reset mechanism is required and slicers are synchronized across pages where the same filter applies (`interaction.resetMechanismRequired`, `interaction.slicerSyncRequired`). | Recommended default; behavior is Requires manual verification |
| Do not add a left or right slicer rail; it breaks the 12-column grid. | Guidance (not machine-enforced) |
| Keep the native filter pane for secondary, technical or page-level filters that users rarely change. Whether it is open or closed by default is not set in config. | Guidance (not machine-enforced) |

See [11-navigation-and-interactions.md](11-navigation-and-interactions.md) for interaction rules.

## 11. Responsive arrangement and resolutions

Power BI scales a `FitToPage` canvas as a whole, so the layout is designed once at 1920 x 1080 and tested at the required resolutions (`accessibility.requiredLaptopResolutions`).

| Resolution | Name | Scale of the 1920 x 1080 canvas (derived) | Handling |
|---|---|---|---|
| 1920 x 1080 | Full HD | 100% | Design size |
| 1600 x 900 | Laptop HD+ | 83.3% (`1600 / 1920`) | Same 16:9 ratio, no letterboxing. `FitToPage` only |
| 1366 x 768 | Laptop WXGA | 71.1% (`1366 / 1920`) | Near 16:9; thin bars may appear. `FitToPage` only |

| Rule | Tier |
|---|---|
| Keep `displayOption` at `FitToPage` so the whole page remains visible on all three resolutions. | Recommended default |
| Do not author a separate layout per resolution and do not resize visuals to suit one screen. | Recommended default |
| Resolution fit and readability at 1600 x 900 and 1366 x 768 are checked by a person. | Requires manual verification |
| Do not shrink fonts below the type scale to make an overcrowded page fit; reduce content instead. Minimum is `typography.minimumFontSizeAnyText` (11). | Mandatory |

Guidance (not machine-enforced): at 1366 x 768 a 13 pt label renders at about 9.2 pt-equivalent and an 11 pt footer at about 7.8 pt-equivalent. This is why 13 pt is the smallest body size and why density must stay low.

### Adapting a mockup to the grid

1. Snap each mockup block to the nearest column span in 3.1 and the nearest row in section 6; do not copy pixel positions from the mockup.
2. Assign blocks to zones: logo, title and navigation to the header; filters to the slicer band; everything else to the content area.
3. If the mockup needs more height than 848, reduce the number of visuals or split the page. Do not shrink spacing below 16 px or fonts below the scale.
4. Aim for at most `performance.maxVisualsPerPageTarget` (15) visuals; more than `performance.maxVisualsPerPageHard` (25) is a WARNING (Recommended default, check PF-001). Counts exclude textboxes, shapes, images and buttons.
5. Replace dense tables with a drill-through or tooltip page where a mockup shows more rows than fit (see section 12).
6. Check the result at all three resolutions in Desktop.

## 12. Tooltip, mobile and special pages

| Page type | Size rule | Config path | Tier |
|---|---|---|---|
| Tooltip | 320 x 240; maximum 480 x 360 | `canvas.specialPurposePages.tooltip` | Allowed exception |
| Mobile | Uses the Power BI mobile layout canvas; exempt from 1920 x 1080 | `canvas.specialPurposePages.mobile` | Allowed exception |
| Other special size | Requires an approved exception record | `canvas.specialPurposePages.approvedSpecial` | Allowed exception |

- A tooltip is a page, not a visual (`visualTypes.tooltipPage`: min 320 x 240, recommended 320 x 240, max practical 480 x 360). Its page size is exempt from PG-001 and PG-002; record the page in the exception register. Apply the same typography and color standards. Zones, header, footer and the 12-column grid do not apply to tooltip pages.
- Keep tooltip content to a few values at 13 pt (`tooltipValues`) with a 16 pt title (`tooltipTitle`); do not shrink fonts to fit.
- Page navigation must not list tooltip pages (`pageNavigator` option `pages.showTooltipPages`, Guidance (not machine-enforced)).
- Mobile layouts are authored in the mobile layout view and are not checked against the 1920 x 1080 rules.

## Validation

| Check ID | What it verifies | Tier |
|---|---|---|
| PG-001 | `width` equals `canvas.width` (1920) | Mandatory |
| PG-002 | `height` equals `canvas.height` (1080) | Mandatory |
| PG-003 | `displayOption` equals `canvas.pbirDisplayOption` (`FitToPage`) | Recommended default |
| PG-004 | Page background equals `surfaces.pageBackground` | Mandatory |
| VZ-001 | Visual inside canvas | Mandatory |
| VZ-002 | Visual inside margins and zones | Mandatory |
| VZ-003 | No overlap except `groups.overlapAllowedTypes` | Mandatory |
| VZ-004 | Grid alignment within `layout.gridSnapTolerance` | Mandatory (`layout.tier`); tolerance Recommended default |
| VZ-005 | Spacing equals 16 px within `layout.spacingTolerance` | Mandatory (`layout.tier`); tolerance Recommended default |
| VZ-006 | Minimum visual size from `visualTypes.*.min` | Recommended default |
| VZ-007 | Cards in a row share the same height | Mandatory |
| VZ-008 | Slicer size follows `sizeVariants.slicer` | Recommended default |
| PF-001 | Visuals per page vs 15 target and 25 hard limit | Recommended default |
| SC-001 | PBIR schema validation with `powerbi-report-author validate` | Tier set by the script; config gives no tier |

Not checked automatically (Requires manual verification): tab order, fit at 1600 x 900 and 1366 x 768, internal padding on each visual, whether the last refresh value is correct.

## Do not

- Do not use a canvas other than Custom 1920 x 1080, or any other aspect ratio, without an approved exception.
- Do not move, resize or repurpose header and footer slots from page to page.
- Do not place data visuals outside 24 px margins or inside the header, slicer band or footer zones.
- Do not overlap data visuals; only shapes, images and text boxes may overlap.
- Do not use gaps other than 16 px, or let rows end before or after y = 1032 without a reason.
- Do not make cards in the same row different heights.
- Do not shrink fonts, padding or spacing to squeeze in more content; split the page instead.
- Do not set a page background with a full-canvas shape or use any color other than `#F5F6F8`.
- Do not author separate layouts per screen size; rely on `FitToPage`.
- Do not leave default slicer selections or unsynchronized slicers without a business requirement.
