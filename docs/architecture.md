# Architecture

```mermaid
flowchart LR
  B[Browser] --> M[Django sessions and CSRF]
  M --> U[URL resolver]
  U --> V[Workspace-scoped views]
  V --> F[Forms and inline formsets]
  F --> O[Django ORM]
  V --> O
  O -->|Development| DB[(SQLite)]
  O -->|Hosted requests| P[Neon pooler] --> PG[(PostgreSQL)]
  Build[Render build migrations] -->|Direct TLS| PG
  B --> W[WhiteNoise static assets]
  V --> T[Django templates]
  T --> B
  V --> N[Notification service]
  N --> O
  U --> A[Password recovery]
  A -->|Development| E[Console mailer]
  A -->|Production with SMTP configured| SMTP[STARTTLS mail provider]
```

## Workspace access

Django apps own their routes, views, forms and models. The [workspace decorator](../accounts/access.py) verifies that the signed-in user has an active membership in the workspace selected in the session. Views scope record lookups to that workspace, and forms restrict related records before validation. Settings lists workspaces with active memberships and allows switching between them. Owners can add registered editors directly. Editors can access every record in a shared workspace, including finances. Adding an editor does not send an invitation email.

## Board ordering and notifications

[Board moves](../projects/views.py) submit a target column and, depending on the control, an insertion anchor or a direction. The server locks the workspace row on PostgreSQL and reindexes the destination column in a transaction. Gaps in the old column do not affect ordering. The drag client refreshes after the server confirms the move. Standard form controls also support keyboard moves. Because ordering spans the workspace, moving up or down in a filtered board may cross a hidden task.

The [notification service](../notifications/services.py) adds reminders for the signed-in user on workspace page visits. Overdue reminders cover invoices with an outstanding balance. Upcoming reminders cover incomplete projects and tasks due from today through the next three days. Reminder keys include the record and date. Payment and message event keys use record IDs, and task event keys use the saved timestamp. Event keys prevent duplicate notifications per workspace and recipient. Events respect the applicable alert preferences, and new message alerts exclude the author. Notifications remain in history after the underlying status changes. The application has no background notification worker.

## Appearance and profile photos

The [base template](../templates/base.html) supplies the account's appearance preference to the [theme script](../static/js/theme.js). Settings stores the preference in the user's profile. The signed-in navigation toggle updates the same field through an authenticated, CSRF-protected POST. The browser resolves System default through its color scheme preference. See the [design system](design-system.md) for theme tokens and layout rules.

The profile form accepts JPEG and PNG files up to 2 MB and checks their decoded dimensions. It re-encodes uploads as JPEG thumbnails. The signed-in photo route serves the current user's photo. Development uses private filesystem storage. When Cloudinary is configured, hosted uploads are stored as authenticated assets and retrieved through signed provider requests. Uploads are unavailable in production without Cloudinary. Replacing an avatar can leave its previous file in storage. See the [deployment guide](../README.md) for provider configuration.
