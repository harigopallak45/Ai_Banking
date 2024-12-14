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
    mobile_number = forms.CharField(
        max_length=15,
        label="Mobile Number",
        widget=forms.TextInput(attrs={'pattern': '[0-9]{10}', 'title': 'Enter a 10-digit mobile number'})
    )
    password = forms.CharField(widget=forms.PasswordInput, label="Password")
    confirm_password = forms.CharField(widget=forms.PasswordInput, label="Confirm Password")

    def clean_mobile_number(self):
        """Validate that the mobile number is unique."""
        mobile_number = self.cleaned_data.get('mobile_number')
        if UserProfile.objects.filter(phone_number=mobile_number).exists():
            raise forms.ValidationError("This mobile number is already registered.")
        return mobile_number

    def clean_confirm_password(self):
        """Ensure the password and confirm password match."""
        password = self.cleaned_data.get('password')
        confirm_password = self.cleaned_data.get('confirm_password')

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")
        return confirm_password

    def clean(self):
        """Run overall form validation logic."""
        cleaned_data = super().clean()
        # Additional global checks (if any) can be done here
        return cleaned_data

    def save(self):
        """Create a new User and UserProfile."""
        cleaned_data = self.cleaned_data
        name = cleaned_data['name']
        mobile_number = cleaned_data['mobile_number']
        password = cleaned_data['password']

        # Check if the user already exists (redundant but acts as a failsafe)
        user, created = User.objects.get_or_create(
            username=mobile_number,
            defaults={'password': password, 'first_name': name}
        )

        if not created:
            raise forms.ValidationError("A user with this mobile number already exists.")

        # Create or update the UserProfile (use get_or_create to avoid duplicate entries)
        UserProfile.objects.get_or_create(
            user=user,
            defaults={
                'phone_number': mobile_number,
                'upi_id': f"{user.username}@bankapp",
                'current_balance': 0.0
            }
        )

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
