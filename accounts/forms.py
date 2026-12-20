from io import BytesIO
from uuid import uuid4

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from PIL import Image, ImageOps

from .models import Profile


class Login(AuthenticationForm):
    username = forms.EmailField(label="Email", max_length=150)

    def clean_username(self):
        return self.cleaned_data["username"].lower()


class Identity(forms.ModelForm):
    email = forms.EmailField(max_length=150)
    first_name = forms.CharField(max_length=100)

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email"]

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if self.instance.username == "demo@freelancehub.example" and email != self.instance.username:
            raise forms.ValidationError("The local demo email is fixed.")
        if email == "demo@freelancehub.example" and self.instance.username != email:
            raise forms.ValidationError("This address is reserved for local demonstration.")
        if User.objects.filter(username__iexact=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This email is registered. Try signing in.")
        return email

    def save(self, commit=True):
        self.instance.username = self.cleaned_data["email"]
        return super().save(commit)


class Signup(Identity, UserCreationForm):
    class Meta(Identity.Meta):
        pass


class Preferences(forms.ModelForm):
    theme = forms.ChoiceField(label="Appearance", choices=Profile.Theme.choices, required=False,
                              help_text="System default follows your device’s appearance.")
    photo = forms.FileField(required=False, widget=forms.FileInput(
        attrs={"accept": "image/jpeg,image/png"}))

    class Meta:
        model = Profile
        exclude = ["user"]
        labels = {"business": "Business name", "tax": "Default tax rate (%)"}
        widgets = {"address": forms.Textarea(attrs={"rows": 2})}

    def clean_theme(self):
        return self.cleaned_data["theme"] or self.instance.theme

    def clean_photo(self):
        upload = self.files.get("photo")
        if not upload:
            return self.instance.photo
        if upload.size > 2_000_000:
            raise forms.ValidationError("Choose an image under 2 MB.")
        try:
            with Image.open(upload, formats=["JPEG", "PNG"]) as image:
                if image.width * image.height > 12000000:
                    raise ValueError
                image.thumbnail((400, 400))
                output = BytesIO()
                ImageOps.exif_transpose(image).convert("RGB").save(output, "JPEG")
                return ContentFile(output.getvalue(), name=f"{uuid4()}.jpg")
        except (OSError, ValueError, Image.DecompressionBombError, SyntaxError):
            raise forms.ValidationError("Use a valid PNG or JPEG up to 12 megapixels.")

    def clean_tax(self):
        value = self.cleaned_data["tax"]
        if not 0 <= value <= 100:
            raise forms.ValidationError("Enter a rate from 0 to 100.")
        return value
