# 08 - Accessibility Standards

## Purpose

Makes reports usable by people with low vision, color-vision differences, keyboard-only navigation and screen readers, and on common laptop screens. Automated checks cover what can be read from PBIR files; the rest is explicitly manual.

## Config source

| Topic | JSON path |
|---|---|
| Contrast, alt text, titles, status, resolutions | `config/design-tokens.json` -> `accessibility.*` |
| Minimum font size and type scale | `typography.minimumFontSizeAnyText`, `typography.components.*` |
| Colors and status colors | `colors.*`, `colors.status.*`, `colors.statusMeaning`, `colors.categorical`, `colors.states` |
| Data visual and decorative visual groups | `config/visual-standards.json` -> `groups.dataVisuals`, `groups.chromeVisuals`, `groups.decorativeAllowedWithoutTitle` |
| Display option | `canvas.pbirDisplayOption` (`FitToPage`), `canvas.pbirDisplayOptionTier` (`recommended`) |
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

`accessibility.tier` is `mandatory`. `accessibility.tierNotes`: "Contrast of text on the default visual background is checked automatically. Tab order, screen reader behavior and resolution fit are manualVerification."

---

## 1. Rules

### 1.1 Text readability and contrast

| Rule | Config value | Tier |
|---|---|---|
| No text smaller than 11 pt. | `typography.minimumFontSizeAnyText: 11` | Mandatory |
| Normal text contrast is at least **4.5:1**. | `accessibility.minimumTextContrastRatio: 4.5` | Mandatory (CL-002) |
| Large text contrast is at least **3.0:1**. Large text is 18 pt or larger. | `minimumLargeTextContrastRatio: 3.0`, `largeTextMinimumPoints: 18` | Mandatory (CL-002) |
| Non-text elements (chart marks, icons, focus indicators, borders that carry meaning) have at least **3.0:1** contrast against their background. | `minimumNonTextContrastRatio: 3.0` | Mandatory; not machine-checked -> Requires manual verification |
| Use the type scale in `typography.components` (for example visual title 18, table values 13, footer 11). | `typography.components.*` | Mandatory |
| Text colors come from the roles `textPrimary` `#18354C` and `textSecondary` `#475569` on the default visual background `#FFFFFF`. | `colors.textPrimary`, `colors.textSecondary`, `colors.visualBackground` | Mandatory |
| Do not truncate meaning: titles wrap; table values do not wrap and use ellipsis. | `typography.wordWrap` | Mandatory |

CL-002 checks text color against the **default visual background**. It does not evaluate text over images, gradients, conditional-formatting backgrounds or custom backgrounds; review those manually (Requires manual verification).

**Palette contrast reference (Guidance - not machine-enforced).** Ratios are calculated with the WCAG 2.x relative-luminance formula from the config hex values against `#FFFFFF`. Re-calculate if the palette changes (`tokenSet.paletteStatus` is `provisional`).

| Color (config path) | Hex | Ratio on `#FFFFFF` | Use as normal text (4.5) | Use as large text / non-text (3.0) |
|---|---|---|---|---|
| `colors.textPrimary` | `#18354C` | 12.71 | Yes | Yes |
| `colors.textSecondary` | `#475569` | 7.58 | Yes | Yes |
| `colors.status.favorable` | `#16805D` | 4.91 | Yes | Yes |
| `colors.status.unfavorable` | `#C53030` | 5.47 | Yes | Yes |
| `colors.status.information` | `#2563EB` | 5.17 | Yes | Yes |
| `colors.status.neutral` | `#64748B` | 4.76 | Yes | Yes |
| `colors.status.warning` | `#D97706` | 3.19 | **No** | Yes |
| `colors.status.notAvailable`, `colors.textDisabled` | `#9CA3AF` | 2.54 | **No** | **No** |
| `colors.categorical[4]` | `#C9A227` | 2.42 | **No** | **No** |
| `colors.categorical[2]` | `#38A3A5` | 3.02 | **No** | Yes (marginal) |

Practical consequence: use warning-colored text only at 18 pt or larger, or pair it with an icon/label in `textPrimary`. Do not use disabled/N-A gray for text that carries information. Disabled-state text (`colors.states.disabled`) is by convention exempt from contrast rules, but it must not be the only place a value appears. For categorical marks below 3.0:1, add data labels, borders or patterns so meaning does not depend on the mark color.

### 1.2 Alt text and titles

| Rule | Config / PBIR property | Tier |
|---|---|---|
| Every **data visual** has alt text. | `accessibility.requireAltTextOnDataVisuals: true`; PBIR `visualContainerObjects.general.altText` in `visual.json` | Mandatory (AC-001) |
| Every data visual has a **meaningful title**. | `accessibility.requireVisualTitles: true`; PBIR `visualContainerObjects.title` | Mandatory (AC-002) |
| Chrome visuals (`textbox`, `shape`, `basicShape`, `image`, `actionButton`, `pageNavigator`, `bookmarkNavigator`) may omit a title. | `visual-standards.json` `groups.decorativeAllowedWithoutTitle` | Allowed exception |
| Alt text states what the visual shows and its main takeaway or how to use it (for example "Bar chart of actual cost by cost code for the selected project; largest category is shown first"). Do not repeat the title only. | n/a | Guidance (not machine-enforced) |
| Titles say what the visual measures, in business words. Avoid "Chart 1" or field-name dumps. Use the title size 18 pt, Semibold (`typography.components.visualTitle`). | `typography.components.visualTitle` | Mandatory (size); Guidance (wording) |
| Alt text quality and accuracy. | n/a | Requires manual verification |

### 1.3 Keyboard, tab order, screen readers

| Rule | PBIR property | Tier |
|---|---|---|
| Tab order follows reading order: header, slicers, KPIs, charts, tables, footer. Set it explicitly. | `position.tabOrder` in `visual.json` | Requires manual verification |
| Every interactive element (slicer, button, navigator) is reachable and operable by keyboard. | n/a | Requires manual verification |
| Visual titles act as headings for screen readers. Set the heading level so page structure is navigable. | `visualContainerObjects.title.heading` | Requires manual verification |
| Screen reader announcements of visuals, slicers and navigation are correct and in a sensible order. | n/a | Requires manual verification |
| Decorative shapes and images are excluded from the tab order or ordered after content. | `position.tabOrder` | Guidance (not machine-enforced) |

Tab order and screen-reader behavior are `manualVerification` per `accessibility.tierNotes`. A validator may read the `tabOrder` values but cannot judge reading order, so those checks stay NOT VERIFIED until a person confirms.

### 1.4 Color-blind-friendly and status indicators

| Rule | Config | Tier |
|---|---|---|
| **Status must not rely on color alone.** Pair status colors with an icon, text label, shape or pattern. | `accessibility.statusMustNotRelyOnColorAlone: true` | Mandatory (design rule); validated by review -> Requires manual verification |
| Use the fixed categorical palette in its fixed order; the same category keeps the same color on every page. | `colors.categorical`, `colors.categoricalNote` | Mandatory (CL-001 palette membership) |
| Do not use status colors for categories. | `colors.categoricalNote` | Mandatory |
| Status colors express business meaning (favorable/unfavorable), not arithmetic sign. | `colors.statusMeaning` | Mandatory |
| Use the sequential palette for ordered magnitude and the diverging palette (neutral) when no good/bad meaning is defined. | `colors.sequential`, `colors.diverging`, `colors.divergingNote` | Recommended default |
| Check the report with a color-vision-deficiency simulator. Avoid red/green as the only distinction. | n/a | Guidance (not machine-enforced) |
| Selected / unselected / disabled states differ by more than hue (fill and text change). | `colors.states` | Recommended default |
| Hover state styling. | `colors.states.hoverTier: manualVerification` | Requires manual verification |

### 1.5 Tooltips

| Rule | Tier |
|---|---|
| Tooltip text uses at least the type-scale sizes: title 16 pt, values 13 pt (`typography.components.tooltipTitle`, `tooltipValues`). | Mandatory |
| A report page tooltip is 320 x 240 (`canvas.specialPurposePages.tooltip`), and must not hold information that is available nowhere else, because tooltips need a hover that keyboard and touch users may not reach. | Guidance (not machine-enforced) |
| Tooltip readability at laptop sizes. | Requires manual verification |

### 1.6 Resolutions and fit

| Rule | Config | Tier |
|---|---|---|
| Pages use a 1920 x 1080 canvas with `FitToPage` display option. | `canvas.width`, `canvas.height`, `canvas.pbirDisplayOption`, `pbirDisplayOptionTier: "recommended"` | Mandatory (canvas size); Recommended default (display option) |
| Pages are legible at **Full HD 1920 x 1080**, **Laptop HD+ 1600 x 900** and **Laptop WXGA 1366 x 768**. | `accessibility.requiredLaptopResolutions` | Requires manual verification |
| At 1366 x 768 the canvas scales to about 71 percent. The 11 pt minimum becomes about 7.8 pt on screen, so avoid 11 pt for essential content. | Derived from config values | Guidance (not machine-enforced) |

## 2. Manual verification procedure

1. Open the published report at each resolution in `accessibility.requiredLaptopResolutions` using the browser window or display scaling; confirm nothing is clipped or unreadable.
2. Press Tab through each page; confirm order, visible focus and that all slicers, buttons and navigators are reachable.
3. Run a screen reader (for example Narrator or NVDA) over each page; confirm titles, alt text and heading levels are announced sensibly.
4. Confirm every status indicator remains understandable in grayscale.
5. Record the result and reviewer, then mark the matching checks as confirmed in the validation record.

## Validation

| Check ID | Area | Tier |
|---|---|---|
| CL-001 | Colors in approved palette | Mandatory |
| CL-002 | Text contrast (default visual background) | Mandatory |
| AC-001 | Alt text on data visuals | Mandatory |
| AC-002 | Visual title | Mandatory |
| PG-003 | Display option (`FitToPage`) | Recommended default |
| Typography IDs (`VC-*`, `CARD-*`, `SLICER-*`, `CHART-*`, `TABLE-*`, `MATRIX-*`) | Font sizes and families | Mandatory |

**Always Requires manual verification:** tab order, screen-reader behavior, hover states, resolution fit, non-text contrast, alt-text quality, status not relying on color alone.

## Do not

- Do not use text below 11 pt.
- Do not rely on color alone for status or categories.
- Do not use warning (`#D97706`) or gray (`#9CA3AF`) for small informational text.
- Do not leave data visuals without alt text or a meaningful title.
- Do not use the same status color for a category, or vary a category's color between pages.
- Do not hide essential information in a hover-only tooltip.
- Do not mark tab order, screen-reader or resolution checks PASS from file inspection alone.
