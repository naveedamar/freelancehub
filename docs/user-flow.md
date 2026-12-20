# User flows

## Workspace navigation

The dashboard links to clients, projects, the task board, invoices, the internal inbox and notifications. Settings manages profile preferences and switches between workspaces where the user has an active membership. Workspace owners can add or remove registered editors. Logging out returns the user to the landing page.

## Authentication and recovery

Signing up validates the email and password, creates a personal workspace and signs the user in. Returning users sign in with their email address and password. Signed-in users can change their password in Settings.

```mermaid
flowchart TD
  Signup --> Workspace[Create personal workspace] --> Dashboard
  Login[Sign in] --> Credentials{Valid credentials?}
  Credentials -->|Yes| Dashboard
  Credentials -->|No| Retry[Retry sign-in]
  Login --> Forgot[Forgot password?]
  Forgot --> Available{Recovery available?}
  Available -->|Local development| Console[Link in Django server terminal]
  Available -->|Production with SMTP| Email[Link sent by email]
  Available -->|Production without SMTP| Disabled[Recovery unavailable]
  Console --> Password[Set a new password]
  Email --> Password
  Password --> Login
```

Django sends a reset link only for an eligible account with a usable password. The confirmation screen uses conditional wording to avoid confirming whether an email address is registered. Local development uses the console mail backend, so the link appears in the server terminal. Treat it as private.

Production uses authenticated SMTP with STARTTLS when the host, username, password and sender address are configured. Without those settings, the recovery page explains that email recovery is unavailable and directs users to the service owner. Production does not use the console mail backend. The [deployment guide](../README.md) lists the SMTP settings.

## Appearance

The navigation toggle switches between Light and Dark. Visitors keep their choice in the current browser. Signed-in users can also choose System default in Settings to follow the device's color scheme. Their profile setting applies after sign-in.

## Invoicing and payments

```mermaid
flowchart TD
  Client --> Builder[Invoice details and line items]
  Builder --> Preview[Preview totals and tax]
  Preview --> Validation{Valid invoice?}
  Validation -->|No| Builder
  Validation -->|Yes| Invoice[Saved invoice]
  Invoice --> Print[Print or save as PDF]
  Invoice --> Payment[Record payment]
  Payment --> Invoice
  Invoice --> Balance{Balance is zero?}
  Balance -->|Yes| Paid
  Balance -->|No| Due{Past due?}
  Due -->|Yes| Overdue
  Due -->|No| Pending
```

Payments are entered manually and can cover part or all of the outstanding balance. A recorded payment locks the invoice against edits.

## Projects and tasks

Projects belong to clients. Tasks contribute to a project's progress based on the share marked Done. Cards can move between board columns or change position within a column through drag-and-drop or the card's move controls. The server validates the destination and saves the new order before the board refreshes.
