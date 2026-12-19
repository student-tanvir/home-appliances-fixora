from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Booking

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=150, required=True, label="Full name")
    class Meta:
        model = User
        fields = ("username", "first_name", "email", "password1", "password2")
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        if commit: user.save()
        return user

class BookingForm(forms.ModelForm):
    scheduled_for = forms.DateTimeField(
        input_formats=["%Y-%m-%dT%H:%M"],
        widget=forms.DateTimeInput(attrs={"type":"datetime-local"}, format="%Y-%m-%dT%H:%M"),
        label="Preferred date and time")
    class Meta:
        model = Booking
        fields = ["customer_name","phone","address","problem_description","scheduled_for"]
        widgets = {"address":forms.Textarea(attrs={"rows":3}),"problem_description":forms.Textarea(attrs={"rows":4})}
    def clean_scheduled_for(self):
        value = self.cleaned_data["scheduled_for"]
        if value <= timezone.localtime(): raise forms.ValidationError("Choose a future date and time.")
        return value
    def clean_phone(self):
        value = self.cleaned_data["phone"].strip()
        if sum(c.isdigit() for c in value) < 10: raise forms.ValidationError("Enter a valid phone number.")
        return value
