from django.contrib.auth.models import User, AbstractUser
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

# Get the custom user model
User = get_user_model()

# UserProfile model to extend user information
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    current_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    def __str__(self) -> str:
        return self.user.username


# Transaction model to store transactions related to a user
class Transaction(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=255)
    date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - ₹{self.amount} - {self.description}"

    class Meta:
        permissions = [
            ("can_view_transactions", "Can view transactions"),
            ("can_edit_transactions", "Can edit transactions"),
        ]


# FrequentTransfer model for frequently used transfer information
class FrequentTransfer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='frequent_transfers')
    recipient_name = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f"{self.user.username} - {self.recipient_name} - ₹{self.amount}"


# Loan model to manage loans associated with users
class Loan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='loans')
    loan_type = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    loan_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.loan_type} - ₹{self.amount}"


# FixedDeposit model for storing fixed deposit details for a user
class FixedDeposit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fixed_deposits')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    duration = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.user.username} - ₹{self.amount} ({self.duration})"


# Balance model to track user balances
class Balance(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='balance')
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    def __str__(self):
        return f"Balance for {self.user.username} - ₹{self.amount}"


# Signal to create a UserProfile instance when a User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
        Balance.objects.create(user=instance)  # Create a balance instance for the user


# Signal to save the UserProfile when a User is saved
@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'userprofile'):
        instance.userprofile.save()
    if hasattr(instance, 'balance'):
        instance.balance.save()  # Save the balance instance when the user is saved


# FundTransfer model to store fund transfers between users
class FundTransfer(models.Model):
    sender = models.ForeignKey(User, related_name='sender', on_delete=models.CASCADE)
    receiver = models.ForeignKey(User, related_name='receiver', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transfer_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Transfer from {self.sender.username} to {self.receiver.username}"


# BillPayment model to record user bill payments
class BillPayment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    bill_type = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    paid = models.BooleanField(default=False)

    def __str__(self):
        return f"Payment of ₹{self.amount} for {self.bill_type} by {self.user.username}"


# CustomUser model to extend the default User model with custom fields
class CustomUser(AbstractUser):
    # Custom fields can be added here, like for example, user’s extra settings.
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='customuser_set',
        blank=True,
        help_text='The groups this user belongs to.'
    )

    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='customuser_permissions',
        blank=True,
        help_text='Specific permissions for this user.'
    )

    def __str__(self):
        return self.username

class CIBIL(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    score = models.DecimalField(max_digits=3, decimal_places=0, default=Decimal('0.00'))

    def __str__(self):
        return f"{self.user.username}'s CIBIL Score"