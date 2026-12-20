# Relational design

Django supplies integer identities, User, sessions and the message-reader join table. The initial migrations are in each model app. All times use timezone-aware Django dates. Financial due dates use the Karachi calendar date.

```mermaid
erDiagram
    USER ||--|| PROFILE : has
    USER ||--|| WORKSPACE : owns
    USER ||--o{ MEMBERSHIP : joins
    WORKSPACE ||--|{ MEMBERSHIP : grants
    WORKSPACE ||--o{ CLIENT : contains
    WORKSPACE ||--o{ PROJECT : scopes
    CLIENT ||--o{ PROJECT : commissions
    PROJECT ||--o{ TASK : contains
    USER o|--o{ TASK : assigned
    WORKSPACE ||--o{ INVOICE : numbers
    CLIENT ||--o{ INVOICE : billed
    PROJECT o|--o{ INVOICE : relates
    INVOICE ||--|{ INVOICE_ITEM : includes
    INVOICE ||--o{ PAYMENT : settles
    WORKSPACE ||--o{ CONVERSATION : scopes
    CLIENT ||--o| CONVERSATION : has
    CONVERSATION ||--o{ MESSAGE : contains
    USER ||--o{ MESSAGE : writes
    USER }o--o{ MESSAGE : reads
    WORKSPACE ||--o{ NOTIFICATION : scopes
    USER ||--o{ NOTIFICATION : receives
```

| Entity | Key data and integrity |
|---|---|
| User, Profile | Normalized email doubles as unique username. One profile contains business data, avatar, tax, currency, alert flags and theme. |
| Workspace, Membership | One personal space per owner. Unique space/member pair. Active editors can work across modules. Revocation retains history. |
| Client | Workspace and name index, company, email, phone, address, notes, archive flag and timestamps. |
| Project | Client and workspace checked in forms, nonnegative budget, ordered dates, priority, status, archive flag and timestamps. |
| Task | Project scopes access. Optional member, title, detail, due, priority, status, position and timestamps. Board index on project, status and position. Primary key breaks ties. |
| Invoice | Client, optional matching project, currency, notes, issue and due dates, tax rate and stored subtotal, tax and total. Workspace and number form a unique pair. |
| InvoiceItem | Description, strictly positive quantity, nonnegative price. Compute line total from the two values. |
| Payment | Protected invoice, positive amount, date, method, notes, globally unique submission token and unique nonblank reference per invoice. |
| Conversation, Message | One thread per client. Store sender, body and timestamp once. Reader membership is many-to-many. |
| Notification | Recipient, workspace, kind, title, message, internal path, read flag and time. Unique event per workspace and recipient. |

## Financial invariants

Two-decimal quantities and prices use round-half-up per line. Sum rounded lines, apply percent, round tax once, then add. For 1.50 × 2.01 the line is 3.02. At 10% tax the total is 3.32. A 1.00 payment leaves 2.32. Zero balance is Paid even after the due date. A positive balance is Overdue only after that date. Status and balance are derived to avoid stale stored values.

The builder locks the workspace counter and stores validated lines and totals in one transaction. Payment recording locks the invoice and checks its current balance. SQLite uses immediate transactions because row locks are unavailable. Production uses PostgreSQL over TLS with the Neon pooler for requests and the direct endpoint for migrations. PostgreSQL concurrency still needs live verification. Payment history locks invoice edits. Protected foreign keys block deletion of linked clients and projects. Workspace consistency across different tables depends on the application forms and scoped lookups. Direct ORM imports must enforce the same relationships.
