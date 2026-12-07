# 11 - Navigation and Interactions

## Purpose

Defines how users move through a report and how visuals affect each other, so that every interaction is intentional, documented and consistent. **Interactions must match business requirements; nothing may filter data unintentionally.**

## Config source

| Topic | JSON path |
|---|---|
| Page navigator slot in the header | `config/design-tokens.json` -> `layout.headerSlots.pageNavigation` (x 1100, y 16, width 796, height 40) |
| Tooltip page size | `canvas.specialPurposePages.tooltip` (320 x 240, max 480 x 360) |
| Navigator and button sizes | `config/visual-standards.json` -> `visualTypes.pageNavigator`, `bookmarkNavigator`, `button` |
| Navigation button type | `typography.components.navigationButtons` (14 pt, Semibold, `textPrimary`) |
| Button and navigator states | `colors.states.selected`, `unselected`, `hover`, `disabled`; `colors.states.hoverTier` |
| Slicer sync, reset, default selections, long lists | `visual-standards.json` -> `interaction.slicerSyncRequired`, `resetMechanismRequired`, `defaultSlicerSelectionsAllowedOnlyWithBusinessRequirement`, `searchEnabledForLongLists`, `longListThreshold` |
| Chrome visuals (no title or alt-text requirement) | `visual-standards.json` -> `groups.chromeVisuals`, `groups.decorativeAllowedWithoutTitle` |
| Dynamic title folder | `data-format-standards.json` -> `semanticModel.displayFolders.preferredTemplate` (`08 - Dynamic Titles`) |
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

`interaction.*` entries have no `tier` key in the config. The scripts do not assign them a check ID, so treat them as **Requires manual verification** unless a check in [10](10-validation-checklist.md) says otherwise.

---

## 1. Navigation

| Item | Standard | Tier |
|---|---|---|
| **Page navigation** | Use a page navigator placed in the header slot `layout.headerSlots.pageNavigation`: x 1100, y 16, width 796, height 40. Its size target is 796 x 40 (min 400 x 32, max practical 1872 x 48). Button text is 14 pt Semibold. | Recommended default (dimensions are design targets); slot position is checked by layout checks VZ-001 to VZ-003 |
| **Navigation states** | Selected, unselected, hover and disabled colors come from `colors.states`. Hover styling is not exposed uniformly. | Mandatory (colors); Requires manual verification (hover) |
| **Bookmark navigation** | A bookmark navigator uses the same 796 x 40 target. Use it for views of the same page (for example "Summary" and "Detail") and keep bookmarks named per [12](12-naming-conventions.md). | Recommended default (size); Guidance (not machine-enforced) for use |
| **Back / home buttons** | Back on drill-through and tooltip-linked pages; home on report pages that are not reachable from the navigator. Buttons target 160 x 40 (min 100 x 32). Provide a text label, not an icon alone. | Recommended default (size); Guidance (not machine-enforced) for use |
| **Page order and names** | Order pages in the order of the business story; names per [12](12-naming-conventions.md). Hide drill-through and tooltip pages from the navigator. | Guidance (not machine-enforced) |
| **Keyboard access** | Navigators and buttons are reachable in the tab order ([08](08-accessibility.md)). | Requires manual verification |

Navigators, bookmarks and buttons are chrome visuals; they may omit a title (`groups.decorativeAllowedWithoutTitle`). Give each button alt text or an accessible text label anyway so screen readers announce the action (Guidance, not machine-enforced).

## 2. Drill-down, drill-through, tooltips

| Item | Standard | Tier |
|---|---|---|
| **Drill-down** | Use hierarchies defined in the model ([06](06-semantic-model.md) section 3.4). State the drill path in the visual title or alt text. | Guidance (not machine-enforced) |
| **Drill-through** | Use a dedicated, hidden page with a drill-through filter on the business key (identifier columns are text, `valueRules.identifiers`). Add a back button. Keep all filters on drill-through only if the business needs them. Name the page `<Subject> Detail`. | Guidance (not machine-enforced) |
| **Report page tooltip** | The page size is **320 x 240** (`canvas.specialPurposePages.tooltip`), maximum **480 x 360**. Tooltip pages are exempt from the 1920 x 1080 rule. Tooltip text uses `tooltipTitle` 16 pt and `tooltipValues` 13 pt. Do not put information in a tooltip that appears nowhere else. | Mandatory (size limits via canvas rule); Guidance (not machine-enforced) for content |
| **Tooltip behavior** | Confirm the tooltip filters on the hovered data point, and displays correctly at the laptop sizes. | Requires manual verification |

## 3. Cross-filtering, cross-highlighting, slicers

| Item | Standard | Tier |
|---|---|---|
| **Cross-filtering vs cross-highlighting** | Cross-filtering removes data from other visuals; cross-highlighting keeps all data and dims the non-selected share. Choose per business meaning: use highlight for part-to-whole comparisons, filter for drill-in. | Guidance (not machine-enforced) |
| **Edit-interactions matrix** | Document, for each page, which source visual affects which target visual and how (Filter, Highlight, None). Turn off interactions that are not wanted, including interactions that would filter KPI cards or reference visuals unintentionally. | Mandatory as a delivery requirement (interactions must match business requirements); correctness Requires manual verification |
| **Slicer synchronization** | Slicers that mean the same thing on several pages (for example Project, Period) are synchronized across pages and use the same slicer position and size. | `interaction.slicerSyncRequired: true`; Requires manual verification |
| **Default slicer selections** | Do not apply default slicer selections unless the business has stated a requirement. Record the requirement. | `interaction.defaultSlicerSelectionsAllowedOnlyWithBusinessRequirement: true`; Requires manual verification |
| **Long lists** | Slicers with more than **20** items have search enabled. | `interaction.searchEnabledForLongLists: true`, `longListThreshold: 20`; Requires manual verification |
| **Slicer layout** | Slicer sizes and band position follow the layout standards (VZ-008). | Recommended default |

### Edit-interactions matrix template

Keep one table per page in the report documentation. Example (illustrative content only):

| Source visual | Target: KPI cards | Target: Cost by cost code | Target: Detail table | Reason |
|---|---|---|---|---|
| Cost by cost code | None | n/a | Filter | KPIs must show the whole project; table shows the selection |
| Slicer: Project | Filter | Filter | Filter | Project is the page scope |
| Slicer: Period | Filter | Filter | Filter | Period is the page scope |

## 4. Reset filters

| Item | Standard | Tier |
|---|---|---|
| **Reset mechanism** | Provide a **Reset** button on every page that has slicers. | `interaction.resetMechanismRequired: true`; Requires manual verification |
| **Implementation** | A button with a bookmark action. The bookmark is created with all slicers in their cleared (default) state and with **Data** captured, then the button is bound to it. | Guidance (not machine-enforced) |
| **Limitation** | The reset only works if the bookmark has the **Data** option enabled, because Data is what stores slicer and filter state. A bookmark that captures only Display or Current page does not clear slicers. Also confirm which slicers and filters the bookmark covers: a bookmark restores exactly what it captured, which may include a stale selection. | Requires manual verification |
| **Native alternative** | Power BI also offers a native button action to clear all slicers. If you use it, verify that it clears the intended slicers and does not remove filters that must stay. | Requires manual verification |
| **Placement** | Place the Reset button in the slicer band (y 88, height 80) at the end of the row; size 160 x 40. | Recommended default (size); Guidance (not machine-enforced) for placement |

## 5. Filter panel and visual headers

| Item | Standard | Tier |
|---|---|---|
| **Filter pane** | Show it only when users need ad-hoc filtering; otherwise hide it and use slicers. Lock filters that define the report scope. | Guidance (not machine-enforced) |
| **Visual header icons** | Keep the visual header off or limited to the actions users need (for example focus mode). Header icons overlay the title area and can hide content. | Guidance (not machine-enforced) |
| **Export data** | `report.json` `settings.exportDataMode` appears as `AllowSummarized` in the project scaffold. Whether users may export summarized data, underlying data or nothing is a **governance decision** for the data owner; do not change it without that decision. | Requires manual verification; governance decision |

## 6. Dynamic titles and subtitles

| Item | Standard | Tier |
|---|---|---|
| **Measure-based** | A dynamic title or subtitle is a text measure bound to the title text through a field (conditional formatting). It states the active scope, for example project and period. | Guidance (not machine-enforced) |
| **Location** | Store these measures in the display folder `08 - Dynamic Titles` (`displayFolders.preferredTemplate`); create the folder only when such measures exist. | Mandatory (display folder regex, SM-005); Recommended default (template) |
| **Naming and docs** | Names and descriptions follow SM-001 to SM-002. Text measures may use `FORMAT` only when a text label is the intended output (`discouragedFunctions` reason for FORMAT); do not use it for numeric measures. | Mandatory; Recommended default (SM-010) |
| **Font** | Title text uses the standard title size of the visual (`visualTitle` 18 pt; subtitle 14 pt). | Mandatory (VC-TITLE-FONT-SIZE, VC-SUBTITLE-FONT-SIZE) |
| **Accessibility** | A dynamic title still needs a meaningful static alt text (AC-001). | Mandatory |

## 7. User guidance

- Tell users how to reset (Reset button) and drill through (right-click or button) with a short text box or a help page. Text boxes are chrome and not counted for PF-001 (`performance.note`).
- Document default behavior of slicers and any applied business default.
- State the data refresh time in the footer `lastRefresh` slot (`layout.footerSlots.lastRefresh`).

## Validation

| Check ID | Area |
|---|---|
| VZ-001, VZ-002, VZ-003 | Navigator, buttons and slicers inside canvas, zones, no overlap |
| VZ-006 | Minimum size of navigators and buttons (`visualTypes`) |
| VZ-008 | Slicer size |
| VC-* / typography IDs | Title and subtitle sizes for dynamic titles |
| AC-001, AC-002 | Alt text and titles on data visuals |
| PF-001 | Visual count (buttons are not counted; see [09](09-performance.md) for navigator counting) |
| SM-001, SM-002, SM-005 | Dynamic title measures |

**Requires manual verification:** edit-interactions matrix, slicer sync, default selections, reset bookmark with Data, drill-through behavior, tooltip behavior, hover states, keyboard flow, export-data governance.

## Do not

- Do not apply default slicer selections without a business requirement.
- Do not leave default Filter interactions on visuals that must not react (for example total KPI cards).
- Do not build a reset button on a bookmark that does not capture Data.
- Do not change `exportDataMode` without a governance decision.
- Do not use `FORMAT()` to format a numeric measure's own value. In a dynamic title, use it only where the text label is the intended output, and expect an SM-010 finding that needs an approved exception or a documented reason.
- Do not rely on tooltips for information users need.
- Do not leave drill-through or tooltip pages visible in the page navigator.
