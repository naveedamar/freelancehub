# FreelanceHub

FreelanceHub is a web application for freelancers and small teams. It connects client records, project work, invoices and payments in one workspace.

## Features

- **Accounts and teams** — Email sign-in, password recovery, personal workspaces and owner-managed editor access.
- **Dashboard** — Upcoming deadlines, project progress, recent activity and payment summaries grouped by currency.
- **Clients** — Search, filter, archive and review related projects, invoices, payments and communication.
- **Projects** — Track deadlines and priorities, assign tasks and reorder cards using drag-and-drop or keyboard controls.
- **Billing** — Build multi-item invoices, preview tax, record partial payments and print or save invoices as PDFs from the browser.
- **Communication** — Record internal notes by client, track read status and review in-app reminders.

## Technology

Python, Django 6.1, Django ORM and Forms, SQLite, Pillow, server-rendered HTML, CSS and vanilla JavaScript. No frontend build step is required.

## Local setup

From the repository root on Fedora, install the system tools and create a virtual environment. Skip environment creation if you already have a working `.venv`.

```bash
sudo dnf install -y git python3 python3-pip
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### Environment

The development defaults work without an environment file. Django reads exported variables. To override the defaults, copy the example once, edit the local copy and load it in the shell that starts Django.

```bash
test -f .env || cp .env.example .env
set -a
source .env
set +a
```

| Variable | Purpose |
| --- | --- |
| `DJANGO_DEBUG` | Defaults to `1` for development. Set to `0` outside local development. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hostnames without spaces. Defaults to localhost and the IPv4 loopback address. |
| `DJANGO_SECRET_KEY` | Required with debug disabled. Development creates an ignored local key if this is empty. |

Keep private credentials, database files and uploaded media outside version control.

### Initialize and run

```bash
python manage.py check
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Open [FreelanceHub locally](http://127.0.0.1:8000/) and choose **Get Started**. The development email backend prints password reset links in the server terminal. Keep that output private.

### Optional demo workspace

Run these commands against a development database only.

```bash
python manage.py seed_demo
python manage.py changepassword demo@freelancehub.example
```

Set a password interactively for the newly created demo user, then sign in with `demo@freelancehub.example`. The command creates 10 fictional clients, 12 projects, 36 tasks and 15 PKR invoices with sample payments and messages. If the address already exists, the seeder leaves it untouched. Do not reset an existing account you do not control.

## Testing

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Optional checks compare JavaScript invoice calculations with the Python implementation using Node.js.

```bash
node tests/money.js
python -m tests.compare_money
```

The browser suite requires Playwright and a Chromium installation.

```bash
python -m pip install playwright
python -m playwright install chromium
FH_BROWSER=1 python manage.py test tests.test_browser
```

## Deployment

The default settings are for local development. **Resolve the known test failure and deployment checks before publishing a live instance.**

1. Install the application in an isolated environment on the target host. Use a dedicated service account and persistent storage for the database and private media. Back up existing data before applying migrations.
2. Set `DJANGO_DEBUG=0`, an explicit host list and a unique secret key through the hosting platform. Never copy the development key or demo database.
3. Configure a production email backend in the deployment settings. The current console backend logs password recovery links. Configure HTTPS enforcement and review HSTS after verifying HTTPS across the intended hosts.
4. Run the following commands with the production settings active. Stop if the deployment checks report unresolved issues.

```bash
python manage.py check --deploy
python manage.py migrate
python manage.py collectstatic --noinput
```

5. Serve `staticfiles/` at `/static/` through the web server. Keep `media/` private. Run the WSGI entry point behind an HTTPS reverse proxy using a production server such as Gunicorn.

```bash
python -m pip install gunicorn
gunicorn --bind 127.0.0.1:8000 config.wsgi:application
```

Verify sign-in, email delivery, asset loading and workspace isolation before enabling public traffic.

## Known limitations

- Profile settings can appear blank after signing in again even when the database contains the saved values.
- Editors have access to all records in a shared workspace, including financial records.
- Client threads are internal records. Reminders run on workspace page visits. There is no external messaging or background scheduler.
- Payments are entered manually. The application does not process cards, file taxes or convert currencies.
- SQLite is the configured database. Switching to PostgreSQL requires separate configuration and concurrency testing.

## Technical documentation

[Architecture](docs/architecture.md) · [Database and financial rules](docs/database.md) · [User flows](docs/user-flow.md) · [Interface conventions](docs/design-system.md)

## License

Distributed under the [MIT License](LICENSE).
