# Database and financial rules

Django supplies the user and session models, integer primary keys and the message-reader join table. Each model app contains its migrations. Datetime fields are timezone-aware. Due dates are calendar dates, and the application evaluates them using the Asia/Karachi time zone.

Django uses the `en-gb` locale with [display formats](../config/formats/en_GB/formats.py) for **DD/MM/YYYY** dates. Calendar fields remain typed dates in the ORM and database. Native form submissions and machine-readable date strings use ISO 8601 (`YYYY-MM-DD`). The server also accepts `DD/MM/YYYY` for text entry when a browser does not provide a date picker. Sorting, validation, overdue checks and payment calculations operate on dates. Reminder event keys retain their ISO dates, and the UI formats reminder dates at render time.

```mermaid
erDiagram
    USER ||--o| PROFILE : has
    USER ||--o| WORKSPACE : owns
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
| User, Profile | The application normalizes email and uses it as the unique username. The profile stores business data, avatar, invoice defaults, alert flags and appearance. |
| Workspace, Membership | One personal space per owner. Unique space/member pair. Active editors can work across modules. Revocation retains history. |
| Client | Workspace and name index, company, email, phone, address, notes, archive flag and timestamps. |
| Project | Client and workspace checked in forms, nonnegative budget, ordered dates, priority, status, archive flag and timestamps. |
| Task | Access is scoped through the project. Each task has an optional assignee, title, description, due date, priority, status, position and timestamps. The board index covers project, status and position. The primary key breaks ordering ties. |
| Invoice | Client, optional matching project, currency, notes, issue and due dates, tax rate and stored subtotal, tax and total. Workspace and number form a unique pair. |
| InvoiceItem | Description, strictly positive quantity and nonnegative unit price. The line total is derived from quantity and unit price. |
| Payment | Protected invoice, positive amount, date, method, notes, globally unique submission token and unique nonblank reference per invoice. |
| Conversation, Message | At most one thread per client. Each message stores its sender, body and timestamp. Readers are associated through a many-to-many relation. |
| Notification | Recipient, workspace, kind, title, message, internal path, read flag and time. Unique event per workspace and recipient. |

New profiles default to Dark. The [appearance migration](../accounts/migrations/0002_profile_theme.py) maps existing dark-mode flags to Light or Dark. System default is stored as a preference and resolved by the browser.

## Financial invariants

The [billing calculations](../billing/money.py) multiply two-decimal quantities and unit prices and round each line half up to two decimals. The subtotal is the sum of rounded lines. Tax is calculated from the subtotal and rounded once before addition. A quantity of 1.50 at 2.01 produces a line total of 3.02, or 3.32 with 10% tax. A payment of 1.00 leaves 2.32 outstanding. A zero balance is Paid even after the due date. A positive balance is Pending through the due date and Overdue after it. The application derives balance and status from invoice and payment data.

On PostgreSQL, the [billing views](../billing/views.py) lock the workspace row while allocating an invoice number and save the number, line items and totals within a transaction. Payment recording locks the invoice row and validates against its current balance. SQLite uses immediate transactions because it does not offer row-level locking. Hosted requests use the Neon pooler over TLS, and migrations use the direct database endpoint. The default SQLite tests do not exercise PostgreSQL row locks.

An invoice with a recorded payment can no longer be edited. Protected foreign keys prevent deletion of clients and projects that have dependent records. Cross-workspace relationship checks live in application forms and scoped lookups, so those checks do not automatically apply to direct ORM writes.
