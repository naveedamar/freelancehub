# User flows
## Main navigation
```mermaid
flowchart TD
  Landing --> Access --> Dashboard
  Dashboard --> Clients --> Projects --> Board
  Clients --> Inbox
  Clients --> Invoices --> Payments
  Dashboard --> Notifications --> Record
  Dashboard --> Settings --> Workspace --> Dashboard
  Settings --> Logout
```

## Authentication
```mermaid
flowchart LR
  Signup --> Validate --> PersonalWorkspace --> Dashboard
  Login --> Credentials{Valid?}
  Credentials -->|Yes| Dashboard
  Credentials -->|No| Retry
  Retry --> ResetRequest --> ConsoleLink --> NewPassword --> Login
  Dashboard --> Logout --> Landing
```

## Invoice creation
```mermaid
flowchart TD
  Client --> Items --> Preview --> Validate{Valid totals and ownership?}
  Validate -->|No| Items
  Validate -->|Yes| Save --> Print
  Save --> Receipt --> Balance{Balance zero?}
  Balance -->|Yes| Paid
  Balance -->|No| Date{Past due?}
  Date -->|Yes| Overdue --> Receipt
  Date -->|No| Pending --> Receipt
```

## Projects and tasks
```mermaid
flowchart LR
  Client --> Project --> Task --> Board
  Board --> Drag --> Validate
  Board --> MoveMenu --> Validate
  Validate -->|Rejected| RetainOrder --> Board
  Validate -->|Accepted| SavePosition --> Progress --> Board
```
