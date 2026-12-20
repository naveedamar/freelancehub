from django.db import migrations, models
from django.utils import timezone


class Migration(migrations.Migration):
    initial = True
    dependencies = [('auth', '0012_alter_user_first_name_max_length'), ('accounts', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="Notification",
            fields=[
                ("id", models.BigAutoField(auto_created=True,
                                           primary_key=True, serialize=False, verbose_name="ID")),
                ("workspace", models.ForeignKey("accounts.Workspace", on_delete=models.CASCADE)),
                ("recipient", models.ForeignKey("auth.User", on_delete=models.CASCADE)),
                ("kind", models.CharField(max_length=16)),
                ("title", models.CharField(max_length=100)),
                ("message", models.TextField()),
                ("link", models.CharField(max_length=200)),
                ("event", models.CharField(max_length=150)),
                ("read", models.BooleanField(default=False)),
                ("created", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "ordering": ["-created"],
                "constraints": [models.UniqueConstraint(fields=["recipient", "workspace", "event"], name="one_event")],
            },
        ),
    ]
