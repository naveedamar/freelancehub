from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth.models import User
from django.core import mail
from django.core.management import call_command
from django.test import Client as Browser, TestCase, override_settings
from django.utils import timezone

from accounts.access import provision
from accounts.models import Membership, Profile
from billing.models import Invoice, Payment
from clients.models import Client
from messaging.models import Message
from notifications.models import Notification
from projects.models import Project, Task


class Portal(TestCase):
    def setUp(self):
        self.today = timezone.localdate()
        self.email = "designer@example.org"
        self.password = uuid4().hex
        self.user = User.objects.create_user(self.email, self.email, self.password, first_name="Alex")
        self.space = provision(self.user)
        self.client.force_login(self.user)
        self.contact = self.space.client_set.create(name="Maple", email="contact@example.org")

    def project_data(self):
        return dict(name="Website", client=self.contact.pk, start=self.today, deadline=self.today,
                    status="Planning", priority="Medium", budget="20.00")

    def invoice_data(self):
        return {"client": self.contact.pk, "issue": self.today - timedelta(days=5), "due": self.today,
                "currency": "PKR", "tax_rate": "10", "items-TOTAL_FORMS": "2", "items-INITIAL_FORMS": "0",
                "items-0-description": "Design", "items-0-quantity": "2", "items-0-unit_price": "25",
                "items-1-description": "Delivery", "items-1-quantity": "1", "items-1-unit_price": "50"}

    def invoice(self):
        response = self.client.post("/billing/new/", self.invoice_data())
        self.assertEqual(response.status_code, 302)
        return self.space.invoice_set.get()

    def payment(self, invoice, amount, token=None):
        return self.client.post(f"/billing/{invoice.pk}/pay/", {
            "amount": amount, "date": self.today, "method": "Cash", "token": token or uuid4()})

    def test_registration_and_login(self):
        self.client.logout()
        data = {"first_name": "Sam", "email": "SAM@example.org",
                "password1": self.password, "password2": self.password}
        self.assertRedirects(self.client.post("/accounts/signup/", data), "/dashboard/")
        self.assertTrue(Membership.objects.filter(
            member__username="sam@example.org", role="owner").exists())
        self.assertRedirects(self.client.post("/accounts/logout/"), "/")
        self.assertEqual(self.client.post("/accounts/signup/", data).status_code, 200)
        self.assertEqual(User.objects.count(), 2)
        self.assertRedirects(self.client.post("/accounts/login/",
                                              {"username": data["email"], "password": self.password}), "/dashboard/")

    def test_password_recovery(self):
        self.client.logout()
        self.assertRedirects(self.client.post("/accounts/password_reset/",
                                              {"email": self.email}), "/accounts/password_reset/done/")
        self.assertEqual(len(mail.outbox), 1)
        link = next(line for line in mail.outbox[0].body.splitlines() if line.startswith("http"))
        path = self.client.get(link).url
        new = uuid4().hex
        self.assertRedirects(self.client.post(
            path, {"new_password1": new, "new_password2": new}), "/accounts/reset/done/")
        self.assertTrue(self.client.login(username=self.email, password=new))

    def test_protected_pages(self):
        self.client.logout()
        for url in ["/dashboard/", "/clients/", "/projects/", "/projects/board/", "/billing/", "/messages/", "/notifications/", "/accounts/settings/"]:
            self.assertTrue(self.client.get(url).url.startswith("/accounts/login/"))

    def test_csrf(self):
        browser = Browser(enforce_csrf_checks=True)
        browser.force_login(self.user)
        self.assertEqual(browser.post("/clients/new/", {}).status_code, 403)

    def test_directory(self):
        data = {"name": "Olive", "email": "olive@example.org"}
        self.client.post("/clients/new/", data)
        contact = self.space.client_set.get(name="Olive")
        url = f"/clients/{contact.pk}/"
        self.client.post(url + "edit/", dict(data, name="Lime"))
        self.assertContains(self.client.get("/clients/?q=lime"), "Lime")
        self.assertNotContains(self.client.get("/clients/?q=lime"), "Maple")
        self.client.post(url + "change/", {"action": "archive"})
        self.assertContains(self.client.get("/clients/?status=Archived"), "Lime")
        self.client.post(url + "change/", {"action": "delete"})
        self.assertFalse(Client.objects.filter(pk=contact.pk).exists())

    def test_project_and_board(self):
        data = self.project_data()
        self.client.post("/projects/new/", data)
        project = Project.objects.get()
        self.assertEqual(project.progress, 0)
        self.client.post(f"/projects/{project.pk}/edit/", dict(data, name="Web"))
        project.refresh_from_db()
        self.assertEqual(project.name, "Web")
        for title in ["Alpha", "Beta"]:
            self.client.post("/projects/tasks/new/", dict(project=project.pk, title=title,
                                                          due=self.today, status="To Do", priority="High", assignee=self.user.pk))
        a, b = list(project.task_set.all())
        path = f"/projects/tasks/{b.pk}/move/"
        self.client.post(path, {"status": "To Do", "before": a.pk})
        self.assertEqual(project.task_set.first(), b)
        self.client.post(path, {"status": "Done"})
        self.assertEqual(project.progress, 50)
        self.assertEqual(self.client.post(path, {"status": "Invalid"}).status_code, 400)
        b.refresh_from_db()
        self.assertEqual(b.status, "Done")
        self.assertContains(self.client.get("/projects/board/"), "Beta")

    def test_payments_and_history(self):
        invoice = self.invoice()
        self.assertEqual((invoice.subtotal, invoice.tax_amount, invoice.total), (100, 10, 110))
        self.assertEqual(invoice.status, "Pending")
        token = uuid4()
        self.payment(invoice, "10.50", token)
        self.payment(invoice, "10.50", token)
        self.assertEqual(invoice.balance, Decimal("99.50"))
        for amount in ["0", "-5", "100", "1.001"]:
            self.payment(invoice, amount)
        self.assertEqual(Payment.objects.count(), 1)
        self.payment(invoice, "99.50")
        self.assertEqual(invoice.status, "Paid")
        self.assertEqual(self.client.get("/dashboard/").context["received"], {"PKR": Decimal("110")})
        self.client.post(f"/clients/{self.contact.pk}/change/", {"action": "delete"})
        self.assertTrue(Client.objects.filter(pk=self.contact.pk).exists())
        self.assertEqual(self.client.get(f"/billing/{invoice.pk}/edit/").status_code, 302)

    @patch("django.utils.timezone.now", return_value=datetime(2028, 3, 3, 20, 30, tzinfo=UTC))
    def test_date_display_and_native_fields(self, _now):
        self.client = Browser()
        self.client.force_login(self.user)
        project = self.space.project_set.create(
            client=self.contact, name="Website", start=date(2028, 2, 29), deadline=date(2028, 3, 5))
        project.task_set.create(title="Review", due=date(2028, 3, 4))
        self.client.post(f"/messages/{self.contact.pk}/", {"body": "Scope agreed"})
        self.assertEqual(self.client.post("/billing/new/", dict(
            self.invoice_data(), issue="2028-02-29", due="2028-03-04")).status_code, 302)
        invoice = self.space.invoice_set.get()
        detail_url = f"/billing/{invoice.pk}/"
        self.assertEqual(self.client.post(detail_url + "pay/", {
            "amount": "10.50", "date": "2028-03-04", "method": "Cash", "token": uuid4(),
        }).status_code, 302)
        self.assertEqual(invoice.balance, Decimal("99.50"))
        self.assertEqual(invoice.status, "Pending")

        pages = {
            "/dashboard/": ["05/03/2028", "04/03/2028"],
            "/projects/": ["05/03/2028"],
            f"/projects/{project.pk}/": ["29/02/2028", "05/03/2028", "04/03/2028"],
            "/projects/board/": ["04/03/2028"],
            "/billing/": ["04/03/2028"],
            detail_url: ["Issued 29/02/2028", "Due 04/03/2028"],
            "/billing/payments/": ["04/03/2028"],
            f"/messages/{self.contact.pk}/": ["04/03/2028, 01:30"],
            "/notifications/": ["04/03/2028, 01:30", "Review · 04/03/2028", "Website · 05/03/2028"],
        }
        for url, dates in pages.items():
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                main = response.content.decode().split('<main id="main"', 1)[1]
                for display_date in dates:
                    self.assertIn(display_date, main)

        reminder = Notification.objects.get(event__startswith="due-")
        self.assertEqual(reminder.message, "Review · 2028-03-04")
        self.assertTrue(reminder.event.endswith("-2028-03-04"))
        self.assertNotContains(self.client.get("/notifications/"), "Review · 2028-03-04")
        self.assertContains(self.client.get("/dashboard/"), "<small>Review · 04/03/2028</small>")

        edit = self.client.get(f"/projects/{project.pk}/edit/")
        self.assertContains(edit, '<html lang="en-gb"')
        self.assertContains(edit, 'type="date" name="start" value="2028-02-29"')
        self.assertContains(edit, 'aria-describedby="id_start_helptext"')
        self.assertContains(edit, "enter DD/MM/YYYY")

    @patch("django.utils.timezone.now", return_value=datetime(2028, 3, 3, 20, 30, tzinfo=UTC))
    def test_date_validation_sorting_and_filters(self, _now):
        self.client = Browser()
        self.client.force_login(self.user)
        project_data = dict(self.project_data(), start="04/03/2028")
        for invalid in ("03/31/2028", "31/02/2028", "2028-03-03"):
            response = self.client.post("/projects/new/", dict(project_data, deadline=invalid))
            self.assertIn("deadline", response.context["form"].errors)
        self.assertEqual(self.client.post("/projects/new/", dict(project_data, deadline="01/04/2028")).status_code, 302)
        april = Project.objects.get()
        self.assertEqual(april.start, date(2028, 3, 4))
        self.assertEqual(april.deadline, date(2028, 4, 1))
        march = self.space.project_set.create(
            client=self.contact, name="March project", start=april.start, deadline=date(2028, 3, 31))
        self.assertEqual(list(self.client.get("/projects/").context["page"]), [march, april])
        march.task_set.create(title="Late task", due=date(2028, 3, 3))
        march.task_set.create(title="Due today", due=date(2028, 3, 4))
        late = self.client.get("/projects/board/?late=1")
        self.assertEqual([task.title for _, tasks in late.context["columns"] for task in tasks], ["Late task"])

        invoice_data = dict(self.invoice_data(), issue="2028-02-29", due="2028-03-03")
        invalid = self.client.post("/billing/new/", dict(invoice_data, due="2028-02-28"))
        self.assertIn("due", invalid.context["form"].errors)
        self.assertEqual(self.client.post("/billing/new/", invoice_data).status_code, 302)
        invoice = self.space.invoice_set.get()
        self.assertEqual(invoice.status, "Overdue")
        self.assertEqual(list(self.client.get("/billing/?status=Overdue").context["page"]), [invoice])
        for payment_date, status in (("2028-02-28", 200), ("2028-03-05", 200),
                                     ("29/02/2028", 302), ("2028-03-04", 302)):
            response = self.client.post(f"/billing/{invoice.pk}/pay/", {
                "amount": "10", "date": payment_date, "method": "Cash", "token": uuid4(),
            })
            self.assertEqual(response.status_code, status)
            if status == 200:
                self.assertIn("date", response.context["form"].errors)
        payments = list(self.client.get("/billing/payments/").context["page"])
        self.assertEqual([payment.date for payment in payments], [date(2028, 3, 4), date(2028, 2, 29)])
        self.assertEqual(invoice.balance, Decimal("90.00"))

    def test_bad_invoice(self):
        for field, value in [("items-0-quantity", "0"), ("items-0-unit_price", "-1"), ("tax_rate", "101"), ("items-TOTAL_FORMS", "0")]:
            data = self.invoice_data()
            data[field] = value
            self.client.post("/billing/new/", data)
        self.assertFalse(Invoice.objects.exists())

    def test_overdue_reminders_and_currency(self):
        invoice = self.invoice()
        invoice.due = self.today - timedelta(days=1)
        invoice.save()
        self.assertEqual(invoice.status, "Overdue")
        self.client.post("/billing/new/", dict(self.invoice_data(), currency="USD"))
        for _ in range(2):
            response = self.client.get("/dashboard/")
        self.assertEqual(response.context["outstanding"], {"PKR": 110, "USD": 110})
        self.assertEqual(Notification.objects.filter(title="Invoice overdue").count(), 1)
        self.client.post("/notifications/read/")
        self.assertFalse(Notification.objects.filter(read=False).exists())

    def test_threads_and_membership(self):
        other = User.objects.create_user("team@example.org", email="team@example.org")
        provision(other)
        path = f"/messages/{self.contact.pk}/"
        self.client.post(path, {"body": "Scope agreed"})
        self.client.post(path, {"body": "Draft approved"})
        self.assertEqual(self.space.conversation_set.count(), 1)
        self.client.post("/accounts/team/", {"email": other.email, "action": "add"})
        self.client.force_login(other)
        self.client.post(f"/accounts/switch/{self.space.pk}/")
        self.assertContains(self.client.get(path), "Scope agreed")
        self.assertEqual(self.client.get(path).context["unseen"], 2)
        self.client.post(path + "read/")
        self.assertEqual(Message.objects.filter(readers=other).count(), 2)
        self.assertEqual(self.client.post("/accounts/team/").status_code, 403)
        Membership.objects.filter(member=other, workspace=self.space).update(active=False)
        self.assertEqual(self.client.get(path).status_code, 404)

    def test_cross_workspace(self):
        invoice = self.invoice()
        self.client.post("/projects/new/", self.project_data())
        project = Project.objects.get()
        task = project.task_set.create(title="Private", due=self.today)
        other = User.objects.create_user("outside@example.org")
        provision(other)
        self.client.force_login(other)
        for path in [f"/clients/{self.contact.pk}/", f"/projects/{project.pk}/", f"/billing/{invoice.pk}/",
                     f"/messages/{self.contact.pk}/", f"/projects/tasks/{task.pk}/"]:
            self.assertEqual(self.client.get(path).status_code, 404)
        self.assertEqual(self.client.post(
            f"/projects/tasks/{task.pk}/move/", {"status": "Done"}).status_code, 404)
        self.assertEqual(self.payment(invoice, 10).status_code, 404)
        self.client.post("/clients/new/", {"name": "Other", "email": "other@example.org"})
        self.client.post("/projects/new/", self.project_data())
        self.client.post("/billing/new/", self.invoice_data())
        self.assertEqual(Project.objects.count(), 1)
        self.assertEqual(Invoice.objects.count(), 1)
        self.assertFalse(Payment.objects.exists())

    def test_persistence(self):
        invoice = self.invoice()
        self.client.post("/accounts/settings/", {"email": self.email, "first_name": "Alex", "business": "Maple Studio",
                                                 "tax": "5.00", "currency": "PKR", "theme": "light"})
        self.client.post("/accounts/logout/")
        self.client.post("/accounts/login/", {"username": self.email, "password": self.password})
        self.assertContains(self.client.get("/accounts/settings/"), "Maple Studio")
        self.assertContains(self.client.get(f"/billing/{invoice.pk}/"), 'data-theme="light"')

    def test_theme_preferences(self):
        self.assertEqual(self.user.profile.theme, Profile.Theme.DARK)
        self.assertContains(Browser().get("/"), 'data-theme="dark"')
        for theme in Profile.Theme.values:
            response = self.client.post("/accounts/theme/", {"theme": theme})
            self.assertEqual(response.json(), {"theme": theme})
            self.assertContains(self.client.get("/"), f'data-account-theme="{theme}"')
            self.assertContains(self.client.get("/dashboard/"), f'data-account-theme="{theme}"')
        self.assertEqual(self.client.post("/accounts/theme/", {"theme": "invalid"}).status_code, 400)
        self.assertEqual(self.client.get("/accounts/theme/").status_code, 405)
        browser = Browser(enforce_csrf_checks=True)
        browser.force_login(self.user)
        self.assertEqual(browser.post("/accounts/theme/", {"theme": "light"}).status_code, 403)
        self.assertEqual(self.client.post("/accounts/settings/", {
            "email": self.email, "first_name": "Alex", "currency": "PKR", "tax": 0,
        }).status_code, 302)
        self.client.logout()
        self.assertEqual(self.client.post("/accounts/theme/", {"theme": "dark"}).status_code, 302)
        self.assertTrue(self.client.login(username=self.email, password=self.password))
        self.assertContains(self.client.get("/accounts/settings/"), 'data-account-theme="system"')
        self.assertContains(self.client.get("/accounts/settings/"), '<option value="system" selected>')

    def test_models_match_migrations(self):
        call_command("makemigrations", check=True, dry_run=True, verbosity=0)

    @override_settings(DEBUG=True)
    def test_demo_repeatable(self):
        for _ in range(2):
            call_command("seed_demo", verbosity=0)
        demo = User.objects.get(username="demo@freelancehub.example")
        self.assertFalse(demo.has_usable_password())
        self.assertEqual(demo.workspace.client_set.count(), 10)
        self.assertEqual(demo.workspace.project_set.count(), 12)
        self.assertEqual(Task.objects.filter(project__workspace=demo.workspace).count(), 36)
        self.assertEqual(demo.workspace.invoice_set.count(), 15)
        self.assertTrue(self.space.client_set.exists())
        self.client.force_login(demo)
        for path in ["/", "/dashboard/", "/clients/", "/projects/", "/billing/", "/billing/payments/",
                     "/projects/board/", "/messages/", "/notifications/", "/accounts/settings/"]:
            self.assertEqual(self.client.get(path).status_code, 200)

    def test_invoice_edit_recalculates(self):
        invoice = self.invoice()
        data = self.invoice_data()
        data["items-INITIAL_FORMS"] = 2
        for index, line in enumerate(invoice.invoiceitem_set.order_by("pk")):
            data[f"items-{index}-id"] = line.pk
            data[f"items-{index}-invoice"] = invoice.pk
        data["items-1-DELETE"] = "on"
        self.client.post(f"/billing/{invoice.pk}/edit/", data)
        invoice.refresh_from_db()
        self.assertEqual(invoice.total, 55)
        self.assertEqual(invoice.invoiceitem_set.count(), 1)

    def test_task_edit_delete(self):
        self.client.post("/projects/new/", self.project_data())
        project = Project.objects.get()
        task = project.task_set.create(title="Review", due=self.today)
        path = f"/projects/tasks/{task.pk}/"
        self.client.post(path, {"project": project.pk, "title": "Reviewed", "due": self.today,
                                "status": "Done", "priority": "High"})
        self.assertEqual(project.progress, 100)
        self.client.post(path + "delete/")
        self.assertEqual(project.progress, 0)
        self.client.post(f"/projects/{project.pk}/change/", {"action": "delete"})
        self.assertFalse(Project.objects.exists())

    def test_invalid_upload(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        upload = SimpleUploadedFile("photo.png", b"invalid bytes", content_type="image/png")
        response = self.client.post("/accounts/settings/", {
            "photo": upload, "first_name": "Alex", "email": self.email, "currency": "PKR", "tax": 0})
        self.assertContains(response, "valid PNG or JPEG")
        self.user.profile.refresh_from_db()
        self.assertFalse(self.user.profile.photo)

    def test_project_client_mismatch(self):
        self.client.post("/projects/new/", self.project_data())
        another = self.space.client_set.create(name="Cedar", email="cedar@example.org")
        data = dict(self.invoice_data(), client=another.pk, project=Project.objects.get().pk)
        self.client.post("/billing/new/", data)
        self.assertFalse(Invoice.objects.exists())

    def test_form_pages(self):
        for path in ["/clients/new/", f"/clients/{self.contact.pk}/", "/projects/new/",
                     "/billing/new/", "/accounts/password_change/", "/accounts/settings/"]:
            self.assertEqual(self.client.get(path).status_code, 200)
