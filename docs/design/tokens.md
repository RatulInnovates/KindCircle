# KindCircle design tokens

**Story:** KC-13 · **Owner:** Sumaiya Sadika · **Used by:** every screen. Urbashi's blood, map and dashboard screens use these too.

These tokens become CSS variables in `frontend/src/styles/tokens.css` in Sprint 2 (KC-17). Use the variable, never the raw hex value.

## 1. Colour

Each text colour below passes WCAG 2.1 AA (4.5:1) on its background. The ratio is listed so nobody has to re-check it.

### Light mode (default)

| Token | Hex | Use | Contrast |
|---|---|---|---|
| `--color-primary` | `#0F766E` | Main buttons, links, active tab (teal: care, health) | 5.5:1 on white |
| `--color-primary-hover` | `#115E59` | Hover and pressed states | 7.6:1 on white |
| `--color-primary-soft` | `#CCFBF1` | Selected chip, highlighted row | background only |
| `--color-danger` | `#B91C1C` | **Critical** blood requests, destructive actions, errors | 6.5:1 on white |
| `--color-danger-soft` | `#FEE2E2` | Background of a critical badge or an error banner | `--color-danger` text on it: 5.4:1 |
| `--color-warning` | `#B45309` | **Urgent** blood requests, pending states | 5.0:1 on white |
| `--color-warning-soft` | `#FEF3C7` | Background of an urgent badge | `--color-warning` text on it: 4.5:1 |
| `--color-success` | `#15803D` | Completed, approved, verified, points earned | 5.0:1 on white |
| `--color-success-soft` | `#DCFCE7` | Background of a success badge | `--color-success` text on it: 4.6:1 |
| `--color-info` | `#1D4ED8` | Info banners, health-data notes | 6.7:1 on white |
| `--color-bg` | `#F8FAFC` | Page background | – |
| `--color-surface` | `#FFFFFF` | Cards, dialogs, inputs | – |
| `--color-border` | `#E2E8F0` | Card and input borders, dividers | – |
| `--color-text` | `#0F172A` | Body text and headings | 17.9:1 on white |
| `--color-text-muted` | `#475569` | Secondary text, timestamps, hints | 7.6:1 on white |
| `--color-text-on-primary` | `#FFFFFF` | Text on primary and danger buttons | – |

### Dark mode (`prefers-color-scheme: dark`, or the toggle in settings)

| Token | Hex |
|---|---|
| `--color-primary` | `#2DD4BF` (text on it uses `#042F2E`) |
| `--color-primary-hover` | `#5EEAD4` |
| `--color-primary-soft` | `#134E4A` |
| `--color-danger` | `#F87171` |
| `--color-danger-soft` | `#450A0A` |
| `--color-warning` | `#FBBF24` |
| `--color-warning-soft` | `#451A03` |
| `--color-success` | `#4ADE80` |
| `--color-success-soft` | `#052E16` |
| `--color-info` | `#93C5FD` |
| `--color-bg` | `#0B1120` |
| `--color-surface` | `#111827` |
| `--color-border` | `#1F2937` |
| `--color-text` | `#F1F5F9` |
| `--color-text-muted` | `#94A3B8` |

### Urgency and status: never colour alone (NFR-8)

| Meaning | Badge | Icon + text |
|---|---|---|
| Critical | danger-soft background, danger text | ⚠ **Critical** |
| Urgent | warning-soft background, warning text | ⏱ **Urgent** |
| Normal | bg background, muted text | **Normal** |
| Open / Matched / In progress | primary-soft, primary text | the status word |
| Completed / Approved | success-soft, success text | ✓ the status word |
| Cancelled / Rejected | bg, muted text, struck-through icon | ✕ the status word |

### Map and chart colours
- Blood requests: `--color-danger` (critical), `--color-warning` (urgent), `--color-primary` (normal) markers, each with a different shape (filled drop, ring, dot).
- Donors: `--color-success` circle. Community reports: `--color-info` square.
- Heatmap (dengue cases, low to high): `#FEF3C7` → `#FCD34D` → `#F59E0B` → `#DC2626` → `#7F1D1D`. Always show the legend with the numbers.
- Trend line: `--color-primary`, 2 px wide, with dots on data points. The trend for deaths is `--color-danger` and dashed.

## 2. Typography

- **Font:** `"Inter", "Hind Siliguri", system-ui, sans-serif`. Hind Siliguri covers Bangla text that people type. Both fonts are free on Google Fonts.
- **Base:** 16 px. Never use smaller than 14 px for text people read (12 px only for map labels and badge text).

| Token | Size / line height | Weight | Use |
|---|---|---|---|
| `--text-xs` | 12 / 16 | 600 | Badges, map labels |
| `--text-sm` | 14 / 20 | 400 | Timestamps, hints, table cells |
| `--text-base` | 16 / 24 | 400 | Body text, inputs, buttons (500) |
| `--text-lg` | 18 / 28 | 600 | Card titles |
| `--text-xl` | 20 / 28 | 700 | Section headings |
| `--text-2xl` | 24 / 32 | 700 | Page titles |
| `--text-3xl` | 30 / 36 | 800 | Stat numbers on dashboards, landing hero |

## 3. Spacing, size and shape

| Token | Value | Use |
|---|---|---|
| `--space-1` … `--space-8` | 4, 8, 12, 16, 20, 24, 32, 40 px | 4 px grid for every gap and padding |
| `--radius-sm` | 6 px | Inputs, badges |
| `--radius-md` | 10 px | Buttons, cards |
| `--radius-lg` | 16 px | Dialogs, bottom sheets |
| `--radius-full` | 9999 px | Avatars, chips |
| `--shadow-card` | `0 1px 2px rgb(15 23 42 / 0.06), 0 1px 3px rgb(15 23 42 / 0.10)` | Cards |
| `--shadow-pop` | `0 10px 30px rgb(15 23 42 / 0.18)` | Dialogs, menus |
| Tap target | at least 44 × 44 px | Every button, icon button and link in a list |
| Focus ring | 3 px `--color-primary` outline, 2 px offset | Every focusable element. Never remove it. |

## 4. Layout

| Breakpoint | Width | Layout |
|---|---|---|
| Mobile (default) | < 640 px | One column, bottom tab bar (Home, Blood, Map, Chat, Me), 16 px side padding |
| Tablet | 640–1023 px | One column, max width 640 px, centred |
| Desktop | ≥ 1024 px | Left sidebar navigation (240 px), content at most 720 px, right column (320 px) for widgets such as urgent requests |

The app must work at 360 px wide with no sideways scrolling.

## 5. Components (names used in every wireframe)

| Component | Notes |
|---|---|
| `Button` | primary, secondary (outline), danger, ghost. Shows a spinner and stays the same width while loading. |
| `Input`, `Select`, `Textarea` | Label always visible above. Error text below in danger colour with an icon. |
| `Card` | surface, border, radius-md, shadow-card, space-4 padding |
| `Badge` | For urgency and status, see the table in section 1 |
| `Avatar` | 40 px round. Initials on primary-soft when there's no photo. |
| `EmptyState` | Icon, one-line title, one sentence, one action button |
| `Skeleton` | Grey blocks the shape of the content, shown while loading. No spinners for whole pages. |
| `Toast` | Bottom centre on mobile, bottom right on desktop. 4 seconds. |
| `Dialog` | Bottom sheet on mobile, centred dialog on desktop. Esc and the backdrop close it. |
| `TabBar` | Mobile only. The active tab uses primary colour and a label. |

## 6. Voice

- Warm and plain: "Thanks, a moderator will review this." not "Report submitted successfully."
- Say what happens next, especially in blood flows: "Donors in Dhaka with O+ will see your request."
- Error messages say how to fix it: "Use at least 8 characters, with a letter and a number."
