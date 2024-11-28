# chatbot/forms.py
from django import forms
from django.contrib.auth.models import User
from .models import Transaction, CustomUser


class RegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")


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

        # Validate if recipient exists
        try:
            recipient_user = CustomUser.objects.get(username=recipient)
        except CustomUser.DoesNotExist:
            raise forms.ValidationError("Recipient not found.")

        # Additional validation can be added for the amount if needed

        return cleaned_data
