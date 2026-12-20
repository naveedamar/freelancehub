from django.db import migrations, models


def copy_theme(apps, schema_editor):
    profiles = apps.get_model("accounts", "Profile").objects.using(schema_editor.connection.alias)
    profiles.filter(dark=False).update(theme="light")


def restore_dark(apps, schema_editor):
    profiles = apps.get_model("accounts", "Profile").objects.using(schema_editor.connection.alias)
    profiles.filter(theme="dark").update(dark=True)


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial")]
    operations = [
        migrations.AddField(
            model_name="profile",
            name="theme",
            field=models.CharField(
                choices=[("light", "Light"), ("dark", "Dark"), ("system", "System default")],
                default="dark",
                max_length=6,
            ),
        ),
        migrations.RunPython(copy_theme, restore_dark),
        migrations.RemoveField(model_name="profile", name="dark"),
    ]
