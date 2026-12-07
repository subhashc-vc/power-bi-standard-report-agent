# 09 - Performance Standards

## Purpose

Keeps reports responsive by limiting visual load, query cost and model size, without ever sacrificing accuracy or business logic. Page-level thresholds are checked automatically; query and model tuning are measured by people with Performance Analyzer.

## Config source

| Topic | JSON path |
|---|---|
| Visuals per page, high-cardinality limit | `config/design-tokens.json` -> `performance.maxVisualsPerPageTarget`, `performance.maxVisualsPerPageHard`, `performance.maxHighCardinalityCategories`, `performance.tier`, `performance.note` |
| Long-list slicer search | `config/visual-standards.json` -> `interaction.searchEnabledForLongLists`, `interaction.longListThreshold` |
| Chrome visuals (not counted) | `visual-standards.json` -> `groups.chromeVisuals` |
| Model rules | `config/data-format-standards.json` -> `semanticModel.relationships`, `semanticModel.dax`, `semanticModel.dateTable` |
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

`performance.tier` is `recommended`. `performance.note`: "Counts exclude textboxes, shapes, images and buttons. Thresholds are validation targets, not Power BI limits."

---

## 1. Thresholds

| Rule | Config value | Tier |
|---|---|---|
| Target at most **15** counted visuals per page. | `performance.maxVisualsPerPageTarget: 15` | Recommended default (PF-001) |
| No more than **25** counted visuals per page. | `performance.maxVisualsPerPageHard: 25` | Recommended default (PF-001) |
| A category field on a chart, legend or slicer has at most **30** distinct categories. | `performance.maxHighCardinalityCategories: 30` | Recommended default; Requires manual verification (distinct count needs model data) |
| Slicers with more than **20** items have search enabled. | `interaction.longListThreshold: 20`, `searchEnabledForLongLists: true` | Guidance (not machine-enforced): no check ID is assigned in the check list |

What does not count: textboxes, shapes, images and buttons (`performance.note`). Everything else, including slicers, counts. `groups.chromeVisuals` also lists `pageNavigator` and `bookmarkNavigator`, which the note does not name; the exact counting of those two types is defined by the validator script, so confirm there.

Exceeding 25 is not a Power BI limit; because `performance.tier` is `recommended`, an excess of either threshold is a WARNING, not a FAIL, unless an approved exception records the reason.

## 2. Report design

| Rule | Tier |
|---|---|
| Split pages that exceed the target: move detail into a drill-through page or a bookmarked view rather than adding visuals. | Guidance (not machine-enforced) |
| Prefer one visual with a field parameter or bookmark toggle over several near-duplicate visuals. | Guidance (not machine-enforced) |
| Limit visual interactions: turn off cross-filtering between visuals that do not need it (see [11](11-navigation-and-interactions.md)). Each interaction triggers queries. | Guidance (not machine-enforced) |
| Avoid high-cardinality fields (IDs, free text, timestamps) on axes, legends, slicers and table columns. Aggregate first or show Top N with the remainder grouped. Do not hide data in a way that changes the business answer; state the Top N rule in the title. | Guidance (not machine-enforced) |
| Avoid tables and matrices with very many rows/columns on the default view; use drill-through for detail. | Guidance (not machine-enforced) |
| Use **Apply** buttons on slicers (query reduction) only where users commonly set several slicers at once, and document it. | Guidance (not machine-enforced) |
| Use filters at the lowest suitable level: visual < page < report. Avoid redundant filters that repeat the same condition. | Guidance (not machine-enforced) |
| Do not stack redundant queries: reuse the same measure in visuals rather than separate near-identical measures. | Guidance (not machine-enforced) |
| Keep images small; avoid large background images. | Guidance (not machine-enforced) |

## 3. Efficient DAX

Standards in [07 - DAX standards](07-dax-standards.md). In short: base measures reused, `VAR` for repeated sub-expressions, no needless iterators, `DIVIDE`, and no `ALL` / `REMOVEFILTERS` / `ALLEXCEPT` without understanding the filter impact (SM-011). Result-preserving rewrites only.

## 4. Model and storage mode

| Topic | Guidance (not machine-enforced) |
|---|---|
| **Import** | Fastest queries; size is bounded by capacity and refresh time. Remove unused columns and tables, reduce precision on high-cardinality numeric/datetime columns only when business results are unaffected, split date and time. |
| **DirectQuery** | Data stays at source; every interaction sends queries. Keep visual counts low, avoid complex DAX and calculated columns, push logic into the source, and use aggregations or composite models where suitable. |
| **Direct Lake** | Reads Delta tables in OneLake. Keep tables narrow and well-partitioned; be aware of fallback to DirectQuery and confirm it does not occur for key visuals. |
| **Model size** | Prefer star schema, avoid wide fact tables, remove columns not used by reports or relationships, and avoid calculated columns where a measure works ([06](06-semantic-model.md)). |
| **Relationships** | Single-direction, many-to-one from fact to dimension (`semanticModel.relationships.preferSingleDirectionCrossFilter`). Use integer or short keys; avoid bi-directional and many-to-many unless approved. |
| **Date table** | Marked date table with `dataCategory: Time` (`semanticModel.dateTable`). |
| **Choosing a mode** | A storage-mode change is a data-source change and needs approval (`semanticModel.preserve`: "data sources"). |

## 5. Performance Analyzer procedure

Use Performance Analyzer in Power BI Desktop to measure before and after any change. This is Requires manual verification; results are not read by the scripts.

1. Open the page. In **View > Performance analyzer**, choose **Start recording**.
2. Choose **Refresh visuals** (or interact with slicers and drill actions) to run the scenario.
3. Expand each visual. Record:
   - **DAX query** duration,
   - **Visual display** duration,
   - **Other** duration (waiting on other work),
   - total duration per visual,
   - number of visuals on the page.
4. Use **Copy query** on slow visuals; run the query in DAX Studio or the modeling tools for server timings if needed.
5. Capture the same steps once from a cold start (fresh open) and once warm (second run). For each, record: report name, page, scenario, storage mode, data volume, date and tester.
6. Fix the slowest visuals first. Re-record after each change and compare. Keep results identical: validate numbers against the previous version before accepting a speed gain.
7. Stop recording and export the results (JSON) to keep as evidence.

## Validation

| Check ID | Area | Tier |
|---|---|---|
| PF-001 | Visuals per page (target 15, upper 25) | Recommended default |
| SM-010, SM-011, SM-012 | DAX patterns that affect performance or correctness | Recommended default |
| SM-015 | Relationship design | Recommended default |
| SM-014 | Marked date table | Recommended default |

**Requires manual verification:** Performance Analyzer timings, high-cardinality category counts, storage-mode fit, Direct Lake fallback, refresh duration, correctness of results after tuning.

## Do not

- Do not trade accuracy or business logic for speed. Every optimization is result-preserving and checked.
- Do not exceed the visual targets without documenting the reason (approved exception).
- Do not put identifiers, free text or timestamps on axes, legends or slicers.
- Do not enable bi-directional filtering or many-to-many relationships to "fix" a slow visual without approval.
- Do not change storage mode, data source or relationships without approval.
- Do not count PASS on performance from file inspection alone; timings require measurement.
