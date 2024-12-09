# chatbot/forms.py
from django import forms
from django.contrib.auth.models import User
from .models import Transaction
from django.core.exceptions import ValidationError
from django import forms
from django.contrib.auth.models import User
from .models import UserProfile
import hashlib


class RegistrationForm(forms.Form):
    name = forms.CharField(max_length=100, label="Full Name")
    mobile_number = forms.CharField(max_length=15, label="Mobile Number", widget=forms.TextInput(
        attrs={'pattern': '[0-9]{10}', 'title': '10-digit mobile number'}))
    password = forms.CharField(widget=forms.PasswordInput, label="Password")
    confirm_password = forms.CharField(widget=forms.PasswordInput, label="Confirm Password")

    def clean(self):
        cleaned_data = super().clean()
        mobile_number = cleaned_data.get("mobile_number")
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        # Check if passwords match
        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")

        # Check if mobile number is already registered
        if User.objects.filter(username=mobile_number).exists():
            raise forms.ValidationError("Mobile number already registered.")

        return cleaned_data

    def save(self):
        cleaned_data = self.cleaned_data
        name = cleaned_data['name']
        mobile_number = cleaned_data['mobile_number']
        password = cleaned_data['password']

        # Create the user
        user = User.objects.create_user(username=mobile_number, password=password, first_name=name)
        return user

class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ['amount', 'description']


class TransferForm(forms.Form):
    recipient = forms.CharField(max_length=150, label="Recipient Username")
    amount = forms.DecimalField(max_digits=10, decimal_places=2, label="Amount")

    def clean(self):
        cleaned_data = super().clean()
        recipient = cleaned_data.get("recipient")
        amount = cleaned_data.get("amount")

        # Additional validation can be added for the amount if needed

        return cleaned_data
