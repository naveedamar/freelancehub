from django.db import migrations, models
from django.utils import timezone


class Migration(migrations.Migration):
    initial = True
    dependencies = [('auth', '0012_alter_user_first_name_max_length'),
                    ('accounts', '0001_initial'), ('clients', '0001_initial')]
    operations = [
        migrations.CreateModel(
            name="Conversation",
            fields=[
                ("id", models.BigAutoField(auto_created=True,
                                           primary_key=True, serialize=False, verbose_name="ID")),
                ("workspace", models.ForeignKey("accounts.Workspace", on_delete=models.PROTECT)),
                ("client", models.OneToOneField("clients.Client", on_delete=models.PROTECT)),
                ("created", models.DateTimeField(auto_now_add=True)),
                ("updated", models.DateTimeField(auto_now=True)),
            ],
            options={

            },
        ),
        migrations.CreateModel(
            name="Message",
            fields=[
                ("id", models.BigAutoField(auto_created=True,
                                           primary_key=True, serialize=False, verbose_name="ID")),
                ("conversation", models.ForeignKey("messaging.Conversation", on_delete=models.PROTECT)),
                ("sender", models.ForeignKey("auth.User", on_delete=models.PROTECT)),
                ("body", models.TextField(max_length=4000)),
                ("created", models.DateTimeField(auto_now_add=True)),
                ("readers", models.ManyToManyField("auth.User", related_name="read_messages", blank=True)),
            ],
            options={

            },
        ),
    ]
