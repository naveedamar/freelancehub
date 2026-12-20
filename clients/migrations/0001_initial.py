from django.db import migrations, models
from django.utils import timezone


class Migration(migrations.Migration):
    initial = True
    dependencies = [('auth', '0012_alter_user_first_name_max_length'), ('accounts', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="Client",
            fields=[
                ("id", models.BigAutoField(auto_created=True,
                                           primary_key=True, serialize=False, verbose_name="ID")),
                ("workspace", models.ForeignKey("accounts.Workspace", on_delete=models.PROTECT)),
                ("name", models.CharField(max_length=120)),
                ("company", models.CharField(max_length=120, blank=True)),
                ("email", models.EmailField()),
                ("phone", models.CharField(max_length=32, blank=True)),
                ("address", models.TextField(blank=True)),
                ("notes", models.TextField(blank=True)),
                ("archived", models.BooleanField(default=False)),
                ("created", models.DateTimeField(auto_now_add=True)),
                ("updated", models.DateTimeField(auto_now=True)),
            ],
            options={
                "indexes": [models.Index(fields=["workspace", "name"], name="client_name_idx")],
            },
        ),
    ]
