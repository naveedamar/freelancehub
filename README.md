# FreelanceHub

FreelanceHub is a web application for freelancers and small teams. It connects client records, project work, invoices and payments in one workspace.

## Live demo and design

[![Live Website](docs/badges/live.svg)](https://freelancehub-bghs.onrender.com/)
[![Figma design reference](docs/badges/figma.svg)](https://www.figma.com/design/zmykEhELsjorSF01zHU34Y/HCI_Project?node-id=0-1)

This repository includes a Render deployment configuration for Neon PostgreSQL. On [Render's free plan](https://render.com/docs/free), the first request after inactivity can be slower while the service starts. The Figma design is a reference for the interface.

## Features

- **Accounts and teams** — Email sign-in, personal workspaces, owner-managed editor access and optional email recovery in production.
- **Dashboard** — Upcoming deadlines, project progress, recent activity and payment summaries grouped by currency.
- **Clients** — Search, filter, archive and review related projects, invoices, payments and communication.
- **Projects** — Track deadlines and priorities, assign tasks and reorder cards using drag-and-drop or keyboard controls.
- **Billing** — Build multi-item invoices, preview tax, record partial payments and print or save invoices as PDFs from the browser.
- **Communication** — Record internal notes by client, track read status and review in-app reminders.
- **Appearance** — Dark mode by default for new users and visitors, with a sun/moon toggle and Light, Dark or System default in account settings.

## Technology stack

| Layer | Technology |
| --- | --- |
| Application | Python, Django 6.1, Django ORM and Forms, Pillow |
| Frontend | Django templates, HTML, CSS and vanilla JavaScript |
| Local development | SQLite and Django’s development server |
| Production database | Neon PostgreSQL with Psycopg |
| Hosting | Render with Gunicorn as the WSGI server |
| Static assets | WhiteNoise with compressed, fingerprinted filenames in production |

## Local setup

Use Python 3.12 or later. The deployment version is pinned in [.python-version](.python-version). The following example installs the system tools on Fedora and creates a virtual environment from the repository root.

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

Leave both database URLs empty for local SQLite. The development defaults allow localhost, create an ignored local signing key and store photos in `media/`. The `DJANGO_SECRET_KEY`, `DJANGO_DEBUG` and `DJANGO_ALLOWED_HOSTS` aliases work when their unprefixed equivalents are absent. Keep credentials, media and database files private.

### Initialize and run

```bash
python manage.py check
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

Open [FreelanceHub locally](http://127.0.0.1:8000/) and choose **Get Started**. For local password recovery, **Forgot password?** uses Django's console mail backend. The recovery link appears in the server terminal for eligible accounts. Keep the link and console output private.

### Optional demo workspace

Run these commands against a development database only.

```bash
python manage.py seed_demo
```

The seeder creates 10 fictional clients, 12 projects, 36 tasks and 15 PKR invoices with sample payments and messages. It leaves an existing demo email or username untouched. If the command reports that it created the demo account, set its initial password interactively with `python manage.py changepassword demo@freelancehub.example`, then sign in with that address.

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

The optional browser suite covers responsive navigation, theme selection and invoice workflows. It requires Playwright, Chromium and permission to start a local test server. The default SQLite suite does not exercise PostgreSQL row locking.

```bash
python -m pip install playwright
python -m playwright install chromium
FH_BROWSER=1 python manage.py test tests.test_browser
```

## Deploy to Render Free with Neon PostgreSQL

The [Blueprint](render.yaml) creates one free Python web service. It does not provision a Render database, disk or separate worker. The [free web service](https://render.com/docs/free) can spin down when idle. Expect a slower first request after inactivity. Keep persistent data off the service filesystem.

### 1. Set up Neon

1. Create a free Neon project in a region near the intended Render service. Choose the branch, database and role for this application. Use an empty database for the first deployment.
2. In **Connect**, enable connection pooling and copy the full PostgreSQL URI into the Render secret `DATABASE_URL`. Its first hostname component ends in `-pooler`.
3. Turn pooling off and copy the direct URI for the same endpoint and database into `DIRECT_DATABASE_URL`. Preserve URL encoding and SSL parameters. See [Neon connection pooling](https://neon.com/docs/connect/connection-pooling).
4. Use a role with permission to create and alter the application's tables for migrations. Do not put either URI in Git, the Blueprint, a command line or screenshots.

Normal requests use the pooled URL. Persistent Django connections, server-side cursors and Psycopg automatic statement preparation are disabled. Both connections require TLS. The build validates that both URLs target the same endpoint and database, then runs migrations through the direct connection. Migrations create and update the PostgreSQL schema independently of the local SQLite database.

### 2. Configure the service

Connect the GitHub repository to Render. Choose **New → Blueprint** and select `render.yaml`, or **New → Web Service** and enter the following values. Use the repository root, Python runtime and Free instance.

| Setting | Value |
| --- | --- |
| Python | `3.14.10` |
| Build command | `bash build.sh` |
| Start command | `gunicorn config.wsgi:application --bind 0.0.0.0:$PORT --workers 1 --threads 2` |
| Health check path | `/health/` |

The Blueprint prompts for the three secrets. For manual deployment, set the same variables in **Environment**. Generate a fresh signing key locally using `python -c 'import secrets; print(secrets.token_urlsafe(64))'` in a private terminal. Copy the result directly to Render and keep it stable across releases.

| Variable | Render configuration |
| --- | --- |
| `SECRET_KEY` | Required. Unique random value of at least 50 characters. |
| `DATABASE_URL` | Required. Pooled Neon URL. |
| `DIRECT_DATABASE_URL` | Required at build time. Direct Neon URL for migrations. |
| `DEBUG` | `False`. Debug mode is rejected on Render or with PostgreSQL. |
| `PYTHON_VERSION` | `3.14.10`. Also pinned in [.python-version](.python-version). |
| `RENDER_EXTERNAL_HOSTNAME` | Supplied automatically by Render. Django includes it in the host and HTTPS origin lists. |
| `ALLOWED_HOSTS` | Optional extra comma-separated hostnames, e.g. `app.example.org`. No wildcards, schemes or ports. Required for production outside Render if no Render hostname is set. |
| `CSRF_TRUSTED_ORIGINS` | Optional extra comma-separated HTTPS origins, e.g. `https://app.example.org`. No paths or wildcards. |
| `PORT` | Supplied by Render. Referenced by the start command. |

Do not copy the local debug or localhost settings from `.env.example` into Render. The production configuration enables secure cookies, HTTPS redirects, a one-hour HSTS policy and stdout logging. Forwarded HTTPS headers are trusted only in the Render configuration. HSTS subdomain coverage and preload remain off. Review ownership and HTTPS support for every affected hostname before enabling either.

### 3. Optional services

**Profile pictures.** Without `CLOUDINARY_URL`, production hides file selection and rejects photo uploads. Other profile settings remain editable. To enable persistent storage, set the complete Cloudinary environment URL as a Render secret before building, then rebuild. The build installs [the optional SDK](requirements-cloudinary.txt). Uploaded avatars are re-encoded as JPEG, saved with authenticated delivery and served through the signed-in photo view. Existing local photos are not transferred. See [Cloudinary access controls](https://cloudinary.com/documentation/control_access_to_media).

**Password recovery.** Production uses SMTP with STARTTLS and keeps reset links out of application logs. Set `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD` and `DEFAULT_FROM_EMAIL` to enable recovery. Set `SMTP_PORT` if the provider uses a port other than the default, 2525. Render Free blocks outbound SMTP on ports 25, 465 and 587. Verify sender authorization and delivery before relying on recovery. Without the required SMTP settings, the recovery page explains that email recovery is unavailable. See [Render's SMTP port rules](https://render.com/articles/can-i-send-email-over-smtp-from-render).

### 4. Build and verify

[build.sh](build.sh) validates configuration, installs dependencies, runs Django deployment checks, collects compressed fingerprinted assets and applies committed migrations through the direct URL. It never runs makemigrations, creates administrators or seeds data. Because migrations run during the build, use backward-compatible schema changes and back up production data before schema releases. A failed deployment can leave successful migrations applied.

After deployment, check `/health/` on the service for HTTP 200 and `{"status":"ok"}`. The health route avoids database queries. To check the application, open the home page and verify static assets load. Register a test account on a deployment you control, sign out and back in, then verify a saved record. Check mail and photo delivery separately when those services are enabled.

### 5. Optional demo data on Neon from Fedora

Use a dedicated Neon demo branch with migrations already applied. Run the following Bash commands from the repository root and enter the pooled URI after verifying the target branch and database. The subshell scopes the database URL and signing key to these management commands.

```bash
(
  set -eu
  source .venv/bin/activate
  unset RENDER RENDER_EXTERNAL_HOSTNAME DIRECT_DATABASE_URL
  export DEBUG=False ALLOWED_HOSTS=localhost
  export SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(64))')"
  read -rsp "Neon pooled URL for the demo database: " DATABASE_URL
  printf '\n'
  export DATABASE_URL
  python manage.py seed_demo --confirm-neon-demo
  read -rp "Only if the demo was just created, type SET to choose its password: " answer
  if [[ "$answer" == SET ]]; then
    python manage.py changepassword demo@freelancehub.example
  fi
)
```

If the demo email or username already exists, the seeder makes no changes. Press Enter at the password prompt in that case. Never reset an existing account without verifying ownership. The command is blocked on Render and requires explicit confirmation for remote use.

### References

[Render Python versions](https://render.com/docs/python-version) · [Blueprint settings](https://render.com/docs/blueprint-spec) · [Render-provided variables](https://render.com/docs/environment-variables) · [WhiteNoise for Django](https://whitenoise.readthedocs.io/en/stable/django.html)

## Known limitations

- Editors have access to all records in a shared workspace, including financial records.
- Client threads are internal records. Reminders run on workspace page visits. There is no external messaging or background scheduler.
- Payments are entered manually. The application does not process cards, file taxes or convert currencies.
- The health check verifies the web process only. Test real PostgreSQL access separately after deployment.

## Technical documentation

[Architecture](docs/architecture.md) · [Database and financial rules](docs/database.md) · [User flows](docs/user-flow.md) · [Design system](docs/design-system.md)

## License

Distributed under the [MIT License](LICENSE).
