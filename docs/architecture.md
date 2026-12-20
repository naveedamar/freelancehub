# Architecture
```mermaid
flowchart LR
  B[Browser HTML CSS JS] --> M[Session authentication and CSRF]
  M --> U[URL resolver]
  U --> V[Workspace-scoped views]
  V --> F[Forms and inline formsets]
  F --> O[Django ORM]
  V --> O
  O -->|Local| DB[(SQLite)]
  O -->|Production| P[Neon pooler] --> PG[(PostgreSQL)]
  Build[Render build migrations] -->|Direct TLS| PG
  B --> W[WhiteNoise static assets]
  V --> T[Shared templates]
  T --> B
  V --> N[Notification service]
  N --> O
  A[Password recovery] -->|Local| E[Console mailer]
  A -->|Hosted when configured| SMTP[STARTTLS mail provider]
```

Each app owns routes and views. Business forms restrict related records before validation. The workspace decorator checks active membership against the session on each protected request. Settings switches only to available workspaces. Owners can add registered editors directly. There is no invitation email. An editor sees all workspace records. Profile and notification preferences belong to the signed-in person.

Board moves post a target column and optional insertion anchor. Reindex the target list inside a transaction. Empty positions in the old list do not change ordering. Drag waits for confirmation before refreshing. Ordinary forms support keyboard moves. All-project ordering is shared, so moving up or down in a filtered view may cross a hidden task.

The notification context runs reminders when rendering workspace pages. It checks unpaid overdue invoices and open project or task deadlines from today through day three. Event keys include record and date. Payment and message events use record IDs. Task updates use the saved timestamp. Each eligible active member receives an event once. New internal message alerts exclude the author. Existing notifications remain history after a status change. There is no background worker.

Profile uploads are limited by size, decoded as JPEG or PNG, reduced to a thumbnail and re-encoded. Only the authenticated profile photo route reads private files. Replacing a photo can leave a previous file in private storage. Local photos use private filesystem storage. Hosted uploads are disabled unless Cloudinary is configured. In that case the server stores authenticated assets and retrieves them through a signed provider request. See the [deployment guide](../README.md).
