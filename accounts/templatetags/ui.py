"""Presentation attributes for Django's existing authentication widgets."""
from django import template

register = template.Library()

AUTH_FIELDS = {
    "first_name": ("First name", "given-name"),
    "last_name": ("Last name", "family-name"),
    "username": ("you@example.com", "username"),
    "email": ("you@example.com", "email"),
    "password": ("Enter your password", "current-password"),
    "old_password": ("Enter your current password", "current-password"),
    "password1": ("Create a password", "new-password"),
    "password2": ("Re-enter your password", "new-password"),
    "new_password1": ("Enter a new password", "new-password"),
    "new_password2": ("Re-enter your new password", "new-password"),
}


@register.filter
def auth_widget(field):
    if field.name not in AUTH_FIELDS:
        return field.as_widget()
    placeholder, autocomplete = AUTH_FIELDS[field.name]
    if field.name == "email" and "password1" in field.form.fields:
        autocomplete = "username"
    attrs = {"placeholder": placeholder, "autocomplete": autocomplete}
    if field.name in ("email", "username"):
        attrs.update(autocapitalize="none", spellcheck="false")
    return field.as_widget(attrs=attrs)
