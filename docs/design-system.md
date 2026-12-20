# Design system

FreelanceHub uses a dark navy palette by default for visitors and new accounts. Light mode uses the same layouts, controls and status labels. The public and workspace navigation bars include a sun/moon toggle. Signed-in users can choose **Light**, **Dark** or **System default** under **Settings → Business and preferences → Appearance**.

The [theme script](../static/js/theme.js) resolves the appearance before the stylesheet loads. Visitors' preferences are stored in the browser. The saved profile preference takes precedence after sign-in and is copied to browser storage. System default follows the device's color scheme, including changes while the page is open.

## Color

The shared tokens are defined in [app.css](../static/css/app.css). The light palette overrides the dark defaults on the document root.

| Role | CSS token | Dark | Light |
| --- | --- | --- | --- |
| Canvas | `--bg` | `#0B1120` | `#F8FAFC` |
| Navigation | `--sidebar` | `#111827` | `#FFFFFF` |
| Cards and forms | `--surface` | `#162033` | `#FFFFFF` |
| Dialogs and popovers | `--elevated` | `#1E293B` | `#FFFFFF` |
| Indigo accent | `--primary` | `#6366F1` | `#4F46E5` |
| Primary action | `--action` | `#4F46E5` | `#4F46E5` |
| Primary action hover | `--action-hover` | `#4338CA` | `#4338CA` |
| Primary text | `--text` | `#F1F5F9` | `#0F172A` |
| Secondary text | `--secondary` | `#94A3B8` | `#475569` |
| Border | `--border` | `#2D3748` | `#E2E8F0` |
| Success | `--success` | `#34D399` | `#15803D` |
| Warning | `--warning` | `#FBBF24` | `#B45309` |
| Error | `--error` | `#F87171` | `#B91C1C` |
| Keyboard focus | `--focus` | `#A5B4FC` | `#4F46E5` |

Paid, Pending and Overdue invoice badges pair color with visible text. Links and focus rings have dedicated colors for each theme.

## Typography and spacing

The font stack starts with Inter and falls back to installed system sans-serif fonts. The root size is 16 px with a 1.5 line height. Workspace content uses 15 px, and standard metadata uses 14 px. Page headings scale from 24 to 30 px. Panel corners have a 12 px radius and form controls an 8 px radius.

Page gutters start at 32 px and shrink to 16 px on narrow screens. Panel padding starts at 24 px and shrinks to 16 px. Standard buttons and text inputs are at least 44 px high. [Shared form fields](../templates/components/fields.html) retain visible labels and include an inline password visibility toggle for password inputs.

Displayed dates use **DD/MM/YYYY**, including invoice previews and printed invoices. Timestamps add a 24-hour time in Asia/Karachi. Native date controls follow the browser’s date order and submit ISO values. The field hint gives **DD/MM/YYYY** for text entry when a picker is unavailable. See [MDN’s date input reference](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/input/date).

## Responsive and accessible behavior

At 960 px and below, the public navigation and workspace sidebar collapse behind menu controls. At 720 px and below, tables display as labeled cards, the board stacks its columns and the inbox shows either the conversation list or the selected thread. Signup name fields stack at 540 px and below.

The interface includes a skip link, visible keyboard focus and button controls as an alternative to dragging board cards. Color and border transitions use a 150 ms duration and are disabled when reduced motion is requested. Printed invoices use a white background and dark text in either theme, with workspace navigation and payment controls hidden.
