# FreelanceHub

**One hub for your entire freelance career.**

FreelanceHub is a web-based Freelance Client & Business Management Portal that brings clients, projects, tasks, invoices, and communication into a single user-centered workspace. It is being developed as a Human-Computer Interaction (HCI) lab project at Bahria University Karachi Campus.

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Figma](https://img.shields.io/badge/Figma-F24E1E?logo=figma&logoColor=white)

## Overview

Freelancers and small agencies often rely on multiple tools to manage everyday business activities. This leads to fragmented information, missed deadlines, billing confusion, and unnecessary context switching. FreelanceHub aims to simplify these workflows through a consistent, accessible, and intuitive interface.

**Project status:** In development. The design is based on an existing Figma prototype. The features and setup below describe the intended implementation and should be updated as development progresses.

## Planned features

| Module | Functionality |
| --- | --- |
| Authentication | Registration, login, logout, and password recovery |
| Dashboard | Active projects, pending invoices, recent messages, and alerts |
| Client management | Add, edit, and manage client records and view their history |
| Project management | Projects, task deadlines, and a Kanban board with To Do, In Progress, and Done columns |
| Invoicing | Invoice creation, configurable tax rates, printable invoices, and manual payment tracking |
| Messaging | Inbox and client-specific message threads |
| Notifications | In-app alerts for overdue invoices and task updates |
| Settings | Profile and notification preferences |

## Human-Computer Interaction

The interface is designed around the following principles:

- **Consistency** — shared visual styles, controls, and navigation across modules.
- **Visibility** — important project and payment information is easy to locate.
- **Feedback** — meaningful status updates, validation messages, and action confirmations.
- **Simplicity** — organized workflows with minimal unnecessary steps.
- **Error prevention** — clear labels, input validation, and confirmation for destructive actions.
- **Accessibility** — readable typography, keyboard navigation, and meaningful text labels alongside colors.
- **Responsive design** — layouts intended to work across desktop and mobile browsers.

Usability testing will evaluate task completion, time on task, errors, and participant satisfaction. Findings will inform iterative design improvements.

## Design prototype

[View the Figma prototype](https://www.figma.com/design/zmykEhELsjorSF01zHU34Y/HCI_Project?node-id=0-1)

## Technology stack

| Layer | Technology |
| --- | --- |
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Django |
| Database | SQLite |
| Architecture | Django Model–View–Template (MVT) |
| Design | Figma |
| Version control | Git and GitHub |

## Getting started

The following setup is intended for the Django implementation once the application files and dependencies have been committed.

### Prerequisites (Fedora Linux)

- Git
- Python 3
- pip

```bash
sudo dnf install git python3 python3-pip -y
```

### Local development

1. Clone the repository using its GitHub clone URL and enter the project directory.

   ```bash
   git clone <repository-url>
   cd freelancehub
   ```

2. Create and activate a virtual environment.

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies.

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Configure any required environment variables using the example configuration provided by the project. Keep secret keys and credentials out of version control.

5. Apply database migrations and start the development server.

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

6. Open [http://127.0.0.1:8000](http://127.0.0.1:8000) in your browser.

### Run tests

```bash
python manage.py test
```

## Proposed repository structure

```text
freelancehub/
├── config/          # Django project configuration
├── accounts/        # Authentication and user profiles
├── dashboard/       # Business overview
├── clients/         # Client records
├── projects/        # Projects and Kanban tasks
├── billing/         # Invoices and payments
├── messaging/       # Client message threads
├── notifications/   # In-app alerts
├── templates/       # HTML templates
├── static/          # CSS, JavaScript, and assets
├── docs/            # HCI research and documentation
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Development roadmap

- [ ] Initialize Django project and database models.
- [ ] Implement authentication and access control.
- [ ] Build dashboard and client management.
- [ ] Implement project management and Kanban workflows.
- [ ] Develop invoicing and manual payment tracking.
- [ ] Add messaging, alerts, and settings.
- [ ] Validate responsive design and accessibility.
- [ ] Conduct usability testing and apply feedback.
- [ ] Complete the final report and demonstrate the application.

## Scope and limitations

Payments are recorded manually. Payment gateway integration, automatic tax filing, native mobile apps, third-party integrations, and real-time message delivery are outside the initial scope. Demo data will be used to protect client privacy.
