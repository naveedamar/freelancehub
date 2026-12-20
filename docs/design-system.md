# Interface conventions

Use a white navigation rail, blue selection state, compact top bar and light canvas. Keep tables aligned and use visible text with each status color. The inbox switches from two panes to one conversation at a time on narrow screens.

The source of truth is [app.css](../static/css/app.css). Shared controls include [form fields](../templates/components/fields.html). Reuse the existing controls and check both themes when adding a screen.

| Element | Convention |
| --- | --- |
| Typography | Inter with system sans-serif fallback, 16px body and 14px metadata |
| Surfaces | Light background #F8FAFC, white panels, #E2E8F0 borders and 10px panel corners |
| Text | #0F172A primary and #475569 secondary in light mode |
| Primary action | #2563EB with #1D4ED8 hover |
| Invoice status | Paid in green, pending in amber and overdue in red, each with a text label |
| Interaction | Visible keyboard focus, minimum 44px button height, reduced-motion support and keyboard alternatives to dragging |
