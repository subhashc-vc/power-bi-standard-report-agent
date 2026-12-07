# Visual Component Library template

> **These files are layout specifications, NOT a complete Power BI project.** A valid PBIP needs a real semantic model, and this repository ships none. `layout.json` and this README describe where one example of each major native visual goes, at which standard size. Every field and measure below is a **placeholder** (`<LIKE_THIS>`) that you replace with an approved name from your own semantic model. Nothing here is a real field name.

All numbers come from `config/design-tokens.json` and `config/visual-standards.json`. If this README and those files disagree, the config files win.

## Purpose

A reference catalog: one example of each major native visual at its standard size and position, split over nine pages so nothing overlaps. Copy a visual (Ctrl+C / Ctrl+V between reports) from the finished library into a real report, or use the sizes here as the lookup for the other templates.

## When to use

- You need the sanctioned size of a visual (small / medium / large card, slicer variants, 928 x 336 chart, 456 x 336 donut, 1872 x 336 table, and so on).
- You are building a custom page and need one-off visuals that still pass the standards.
- You are training authors on the formatting standards.

It is not a report to publish to end users.

## Files

| File | Purpose |
| --- | --- |
| `layout.json` | Machine-readable layout. Eight standard pages (1920 x 1080) and one tooltip page (320 x 240). |
| `README.md` | This specification. |

## Page anatomy

Every standard page uses the same chrome: header (background band, logo, page title, page navigator at the header slots) and footer (background band, footer text, last refresh at the footer slots). Content visuals sit in the content zone (y 184 - 1032, x 24 - 1896). Only `Cards and Slicers` uses the slicer band (y 88, height 80). Chart rows use height 336 with a 16 px gap, so two rows fit per page (y = 184 and 536).

Chrome rows common to all standard pages (identical coordinates on every page):

| id | Role | PBIR visualType | x | y | width | height |
| --- | --- | --- | --- | --- | --- | --- |
| header-background | background (layer) | shape | 0 | 0 | 1920 | 72 |
| footer-background | background (layer) | shape | 0 | 1048 | 1920 | 32 |
| header-logo | header-logo | image | 24 | 16 | 160 | 40 |
| page-title | page-title | textbox | 200 | 12 | 884 | 48 |
| page-navigator | page-navigator | pageNavigator | 1100 | 16 | 796 | 40 |
| footer-text | footer | textbox | 24 | 1048 | 1200 | 32 |
| last-refresh | last-refresh | textbox | 1296 | 1048 | 600 | 32 |

### Page 1: Cards and Slicers

| id | Role | PBIR visualType | x | y | width | height |
| --- | --- | --- | --- | --- | --- | --- |
| slicer-small | slicer | slicer | 24 | 88 | 220 | 80 |
| slicer-medium | slicer | slicer | 260 | 88 | 300 | 80 |
| slicer-large | slicer | slicer | 576 | 88 | 360 | 80 |
| slicer-date-range | slicer | slicer | 952 | 88 | 400 | 80 |
| reset-filters-button | button | actionButton | 1736 | 108 | 160 | 40 |
| card-small | kpi-card-small | cardVisual | 24 | 184 | 220 | 120 |
| card-medium | kpi-card-medium | cardVisual | 260 | 184 | 360 | 144 |
| card-large | kpi-card-large | cardVisual | 636 | 184 | 456 | 160 |
| kpi-visual | kpi-visual | kpi | 1108 | 184 | 360 | 160 |
| slicer-list | slicer | slicer | 24 | 360 | 300 | 336 |
| multirow-card | multi-row-card | multiRowCard | 340 | 360 | 456 | 288 |
| slicer-button | slicer | advancedSlicerVisual | 812 | 360 | 928 | 80 |
| slicer-relative-date | slicer | slicer | 812 | 456 | 300 | 80 |
| slicer-numeric-range | slicer | slicer | 1128 | 456 | 360 | 80 |

The three card variants sit side by side only to compare sizes, so they use the roles `kpi-card-small`, `-medium` and `-large`. In a real report all cards in one row must have the same height (role `kpi-card`). Within the slicer band the variants are 220 / 300 / 360 / 400 wide with 16 px gaps; the Reset filters button is 160 x 40, centered in the band (y = 108) and right-aligned.

### Page 2: Bar and Column Charts

| id | Role | PBIR visualType | x | y | width | height |
| --- | --- | --- | --- | --- | --- | --- |
| chart-clustered-bar | chart | clusteredBarChart | 24 | 184 | 928 | 336 |
| chart-stacked-bar | chart | barChart | 968 | 184 | 928 | 336 |
| chart-clustered-column | chart | clusteredColumnChart | 24 | 536 | 928 | 336 |
| chart-stacked-column | chart | columnChart | 968 | 536 | 928 | 336 |

### Page 3: Line and Area Charts

| id | Role | PBIR visualType | x | y | width | height |
| --- | --- | --- | --- | --- | --- | --- |
| chart-line | chart | lineChart | 24 | 184 | 928 | 336 |
| chart-area | chart | areaChart | 968 | 184 | 928 | 336 |
| chart-stacked-area | chart | stackedAreaChart | 24 | 536 | 928 | 336 |
| chart-combo | chart | lineClusteredColumnComboChart | 968 | 536 | 928 | 336 |

### Page 4: Part-to-Whole and Distribution

| id | Role | PBIR visualType | x | y | width | height |
| --- | --- | --- | --- | --- | --- | --- |
| chart-pie | chart | pieChart | 24 | 184 | 456 | 336 |
| chart-donut | chart | donutChart | 496 | 184 | 456 | 336 |
| chart-funnel | chart | funnel | 968 | 184 | 456 | 336 |
| chart-treemap | chart | treemap | 1440 | 184 | 456 | 336 |
| chart-scatter | chart | scatterChart | 24 | 536 | 928 | 336 |
| chart-waterfall | chart | waterfallChart | 968 | 536 | 928 | 336 |

### Page 5: Ribbon Map and Gauge

| id | Role | PBIR visualType | x | y | width | height |
| --- | --- | --- | --- | --- | --- | --- |
| chart-ribbon | chart | ribbonChart | 24 | 184 | 928 | 336 |
| chart-map | chart | azureMap | 968 | 184 | 928 | 336 |
| chart-gauge | chart | gauge | 24 | 536 | 360 | 240 |

### Page 6: Tables and Matrices

| id | Role | PBIR visualType | x | y | width | height |
| --- | --- | --- | --- | --- | --- | --- |
| table-example | table | tableEx | 24 | 184 | 1872 | 336 |
| matrix-example | matrix | pivotTable | 24 | 536 | 1872 | 336 |

### Page 7: Decomposition Tree

| id | Role | PBIR visualType | x | y | width | height |
| --- | --- | --- | --- | --- | --- | --- |
| decomposition-tree | chart | decompositionTreeVisual | 24 | 184 | 1872 | 688 |

### Page 8: Key Influencers and Components

| id | Role | PBIR visualType | x | y | width | height |
| --- | --- | --- | --- | --- | --- | --- |
| key-influencers | chart | keyDriversVisual | 24 | 184 | 928 | 688 |
| text-box-example | text-box | textbox | 968 | 184 | 456 | 48 |
| action-button-example | button | actionButton | 968 | 248 | 160 | 40 |
| image-example | image | image | 1144 | 248 | 160 | 40 |
| bookmark-navigator-example | bookmark-navigator | bookmarkNavigator | 968 | 304 | 796 | 40 |
| shape-example | shape | shape | 968 | 360 | 456 | 336 |

The page navigator example is the header navigator present on every page.

### Page 9: Tooltip (320 x 240, tooltip page)

| id | Role | PBIR visualType | x | y | width | height |
| --- | --- | --- | --- | --- | --- | --- |
| tooltip-title | page-title | textbox | 16 | 16 | 288 | 32 |
| tooltip-kpi | kpi-card | cardVisual | 16 | 64 | 288 | 160 |

## Required measures and dimensions (placeholders)

| Placeholder | Used by |
| --- | --- |
| `<KPI_MEASURE>`, `<COMPARISON_MEASURE>`, `<TARGET_MEASURE>`, `<TREND_AXIS_FIELD>` | cards, KPI visual, gauge |
| `<MEASURE>`, `<MEASURE_A>` ... `<MEASURE_C>` | all single-measure charts, tables, multi-row card |
| `<CATEGORY_FIELD>`, `<SERIES_FIELD>`, `<DATE_OR_CATEGORY_FIELD>`, `<DATE_HIERARCHY_FIELD>`, `<DATE_FIELD>` | bar, column, line, area, ribbon |
| `<COLUMN_MEASURE>`, `<LINE_MEASURE>` | combo chart |
| `<X_MEASURE>`, `<Y_MEASURE>`, `<ENTITY_FIELD>` | scatter, table, multi-row card |
| `<STAGE_FIELD>` | funnel |
| `<LOCATION_FIELD>` | Azure map |
| `<ROW_FIELD>`, `<COLUMN_FIELD>` | matrix |
| `<DIMENSION_FIELD>`, `<DIMENSION_FIELD_1>` ... `<DIMENSION_FIELD_3>`, `<NUMERIC_FIELD>` | slicers, decomposition tree |
| `<TARGET_FIELD>`, `<EXPLANATORY_FIELDS>` | key influencers |
| `<TOOLTIP_TITLE_FIELD>`, `<TOOLTIP_KPI_MEASURE>` | tooltip page |
| `<BUTTON_LABEL>`, `<BOOKMARK_GROUP>`, `<IMAGE_RESOURCE>`, `<SHAPE_PURPOSE>`, `<SECTION_HEADING_TEXT>` | components page |
| `<ORGANIZATION_LOGO_IMAGE>`, `<PAGE_TITLE_TEXT>`, `<PAGE_NAVIGATION>`, `<FOOTER_TEXT>`, `<LAST_REFRESH_TIMESTAMP_MEASURE>` | chrome |

## Slicer, navigation and interaction guidance

- Slicer style cannot be read from `visualType` alone (`slicer` covers dropdown, list, date range, relative date and numeric range through its `data.mode` setting). The README table above names the intended style; check the exact option name in Desktop or with `powerbi-report-author formatting describe-property slicer data mode`.
- Sync slicers across pages for the same field, avoid default selections unless a business requirement says so, enable search on lists over 20 items, and provide a Reset filters bookmark button.
- Pie charts: 5 or fewer slices. Keep categorical colours in fixed order; do not use status colours for categories.
- Navigators: page navigator is in the header slot; the bookmark navigator and button examples are on page 8. Keep the bookmark navigator at 796 x 40 (maximum 1872 x 48).
- Tooltip: assign the Tooltip page to chart visuals via Format > Tooltip > Type = Report page.

## Accessibility notes

- Alt text and a visible title on every data visual; decorative shapes and images are marked decorative and hidden from the tab order.
- Colour must not be the only carrier of meaning (use labels, icons or patterns). Text contrast 4.5:1; non-text contrast 3:1; fonts 11 pt or larger.
- Tab order follows `tabOrder` in `layout.json`. Verify with the keyboard in Desktop. Check page fit at 1920 x 1080, 1600 x 900 and 1366 x 768.

## Manual Power BI Desktop setup instructions

1. Open Power BI Desktop and create a **new report** connected to your approved semantic model.
2. **Format > Page > Canvas settings**: **Type = Custom**, **Width = 1920**, **Height = 1080**; **Page view = Fit to page**.
3. **View > Themes > Browse for themes**: choose `themes\enterprise-powerbi-theme.json`.
4. Create the pages in the order above, names exactly as listed. Make page 9 a tooltip: **Canvas settings > Type = Tooltip** (320 x 240) and **Page information > Allow use as tooltip = On**.
5. For each visual in each table, add the visual and set **Format > General > Properties X, Y, Width, Height** exactly as listed. Do the chrome first (copy the same seven chrome visuals to every standard page).
6. Format following the standards: visual title 18 pt Semibold; card callout 40 pt (36 - 44) Semibold, label 16 pt, reference 13 pt; slicer title 14 pt Semibold, values 14 pt; axis labels 13 pt, axis titles 14 pt Semibold, data labels 13 pt, legend Top; tables and matrices header 14 pt Semibold on `#E9EEF3`, values 13 pt, alternate rows `#F5F6F8`, vertical gridlines off; value axis of bar and column charts starts at zero.
7. Container: background `#FFFFFF`, border 1 px `#E2E5E9`, radius 8, shadow off, padding 16 px.
8. Bind each placeholder to a real field, add alt text, set the tab order and the Reset bookmark.

## Agent/PBIR instructions

1. Scaffold the project (use `--model-path` for a real co-located model; otherwise a placeholder binding is written and must be repointed):

   ```powershell
   powerbi-report-author scaffold reports\<REPORT_FOLDER> --name "<REPORT_NAME>" --page-name "Cards and Slicers" --model-path ..\<MODEL_NAME>.SemanticModel
   ```

2. Add the other eight pages, then add every visual of each page from `templates\visual-component-library\layout.json` with its `visualType`, x, y, width, height, `z` and `tabOrder`.
3. Look up valid formatting objects and properties with `powerbi-report-author catalog` and `powerbi-report-author formatting describe-object`; never invent property names. Apply `formattingRules` from `config/visual-standards.json`. Use `catalog` to confirm the slicer mode values for each slicer style.
4. Bind placeholders only once a semantic model exists.
5. Validate:

   ```powershell
   powerbi-report-author validate reports\<REPORT_FOLDER>
   python scripts\validate-report.py reports\<REPORT_FOLDER>
   ```

6. Re-check the layout file with `python -m unittest tests.test_templates -v`.

## Limitations

- Layout specification only; not a PBIP, no semantic model, cannot be opened in Desktop as is.
- Card variants are shown at different heights on one page on purpose (comparison only). Decomposition tree is 1872 x 688 (recommended size) and therefore has a page to itself; key influencers is 928 x 688.
- Gauge is 360 x 240 and the slicer examples in the content zone (list, button, relative date, numeric range) are not in the slicer band; slicer widths do not snap to grid columns.
