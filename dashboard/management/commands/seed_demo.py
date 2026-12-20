from datetime import timedelta
from decimal import Decimal
from uuid import uuid4

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from accounts.access import provision
from billing.money import totals
from notifications.services import notify, reminders


class Command(BaseCommand):
    help = "Create an isolated fictional demo once."

    def add_arguments(self, parser):
        parser.add_argument("--confirm-neon-demo", action="store_true",
                            help="Explicitly allow fictional data in the configured PostgreSQL database.")

    @transaction.atomic
    def handle(self, *args, **options):
        if (settings.PRODUCTION or not settings.DEBUG) and not (
            options["confirm_neon_demo"] and not settings.ON_RENDER
            and settings.DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql"
        ):
            raise CommandError("Remote demo creation requires a local terminal and --confirm-neon-demo.")
        email = "demo@freelancehub.example"
        if User.objects.filter(Q(username__iexact=email) | Q(email__iexact=email)).exists():
            self.stdout.write("Demo address already exists. No changes made.")
            return
        user = User.objects.create_user(email, email=email, password=None,
                                        first_name="Ari", last_name="Noor")
        space = provision(user)
        space.name = "Northlight Studio"
        today = timezone.localdate()
        day = timedelta(days=1)
        clients = []
        for n, name in enumerate(["Cedar Loom", "Orbit Leaf", "Canvas Cove", "Cobalt Grove", "Nimble Kite",
                                  "Dawn Atlas", "Quill Harbor", "Amber Ridge", "Fern Labs", "Studio Indigo"]):
            client = space.client_set.create(
                name=name, company=name + " Design", email=f"team{n}@example.org")
            clients.append(client)
            thread = space.conversation_set.create(client=client)
            note = thread.message_set.create(sender=user, body=f"Reviewed the brief for {
                                             name}. Send the next draft on Friday.")
            note.readers.add(user)
        projects = []
        for n, name in enumerate(["Website redesign", "Editorial system", "Mobile checkout", "Packaging refresh",
                                  "Analytics portal", "Onboarding guide", "Storefront", "Brand guidelines", "Booking flow",
                                  "Product catalogue", "Accessibility review", "Campaign launch"]):
            project = space.project_set.create(client=clients[n % 10], name=name, start=today - 35 * day,
                                               deadline=today + (n + 1) * day, budget=38000 + n * 2500, priority=["Low", "Medium", "High", "Urgent"][n % 4],
                                               status=["In Progress", "Planning", "In Progress", "On Hold", "Completed"][n % 5])
            projects.append(project)
            for k, title in enumerate(["Confirm scope", "Review design", "Deliver files"]):
                project.task_set.create(title=f"{title} · {name}", assignee=user, priority=project.priority,
                                        due=project.deadline - (2 - k) * day, position=n * 3 + k,
                                        status="Done" if project.status == "Completed" else ["Done", "In Progress", "To Do"][k])
        for n in range(15):
            project = projects[n % 12]
            price = Decimal(12000 + n * 1000)
            subtotal, tax, total = totals([(Decimal(2), price)], Decimal(5))
            invoice = space.invoice_set.create(project=project, client=project.client, number=n + 1,
                                               issue=today - 30 * day, due=today + (-4 if n % 3 == 2 else 7) * day,
                                               currency="PKR", tax_rate=5, subtotal=subtotal, tax_amount=tax, total=total)
            invoice.invoiceitem_set.create(description=project.name, quantity=2, unit_price=price)
            if n % 3 != 2:
                paid = invoice.payment_set.create(amount=total if n % 3 == 0 else total / 2,
                                                  date=today - n * day, method="Bank transfer", reference=f"DEMO-{n}", token=uuid4())
                notify(space, "invoice", "Payment recorded", str(invoice),
                       f"/billing/{invoice.pk}/", f"payment-{paid.pk}")
        space.next_invoice = 16
        space.save()
        reminders(space, user)
        self.stdout.write("Demo created. Set a password with manage.py changepassword " + email)
