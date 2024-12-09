from django.contrib.auth import get_user_model
from django.db import models, transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.exceptions import ValidationError
import re

# Get the custom user model
User = get_user_model()

# UserProfile model to include UPI information and balance
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    upi_id = models.CharField(max_length=255, blank=True, null=True)  # New field for UPI ID
    current_balance = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    def __str__(self) -> str:
        return self.user.username

    def validate_upi_id(value):
        """ Validate UPI ID format """
        if value and not re.match(r'^[a-zA-Z0-9_.-]+@upi$', value):
            raise ValidationError('Invalid UPI ID format.')

    def clean(self):
        if self.upi_id:
            self.validate_upi_id(self.upi_id)


# Transaction model to store transactions related to a user
class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('deposit', 'Deposit'),
        ('withdrawal', 'Withdrawal'),
        ('loan', 'Loan'),
        ('fund_transfer', 'Fund Transfer'),
        ('bill_payment', 'Bill Payment'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    description = models.CharField(max_length=255)
    date = models.DateTimeField(auto_now_add=True)
    transaction_type = models.CharField(max_length=50, choices=TRANSACTION_TYPES)

    def __str__(self):
        return f"{self.user.username} - ₹{self.amount} - {self.description}"

    class Meta:
        permissions = [
            ("can_view_transactions", "Can view transactions"),
            ("can_edit_transactions", "Can edit transactions"),
        ]


# BillPayment model to record user bill payments
class BillPayment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    bill_type = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    paid = models.BooleanField(default=False)

    def __str__(self):
        return f"Payment of ₹{self.amount} for {self.bill_type} by {self.user.username}"

    def pay_bill(self):
        """Handle bill payment logic."""
        user_balance = self.user.userprofile.balance
        if user_balance < self.amount:
            raise ValueError("Insufficient funds for bill payment")

        # Deduct balance for the bill payment
        self.user.userprofile.balance -= self.amount
        self.user.userprofile.save()

        self.paid = True
        self.save()

        # Create a transaction record for the bill payment
        Transaction.objects.create(
            user=self.user,
            amount=self.amount,
            description=f"Bill payment for {self.bill_type}",
            transaction_type='bill_payment'
        )


# Loan model to manage loans associated with users
class Loan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='loans')
    loan_type = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    loan_date = models.DateTimeField(auto_now_add=True)
    repaid = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.user.username} - {self.loan_type} - ₹{self.amount}"

    def repay_loan(self, amount):
        """Repay part of the loan"""
        if self.repaid:
            raise ValueError("Loan has already been fully repaid")

        user_balance = self.user.userprofile.balance
        if user_balance < amount:
            raise ValueError("Insufficient funds for loan repayment")

        self.user.userprofile.balance -= amount
        self.user.userprofile.save()

        # Create a transaction record for loan repayment
        Transaction.objects.create(
            user=self.user,
            amount=amount,
            description=f"Loan repayment for {self.loan_type}",
            transaction_type='loan'
        )


# FixedDeposit model for storing fixed deposit details for a user
class FixedDeposit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='fixed_deposits')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    duration = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.user.username} - ₹{self.amount} ({self.duration})"


# Signal to create a UserProfile when a User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)


# Signal to save the UserProfile when a User is saved
@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    if hasattr(instance, 'userprofile'):
        instance.userprofile.save()


# FrequentTransfer model to track frequent transfers between users
class FrequentTrans(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_transfers')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_transfers')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    max_frequency = models.IntegerField(default=5)
    transfers = models.JSONField(default=list)

    def __str__(self):
        return f"Frequent Transfer from {self.sender.username} to {self.receiver.username}"

    def add_transfer(self, amount):
        """ Adds a new transfer while checking the frequency limit. """
        if len(self.transfers) >= self.max_frequency:
            self.transfers.pop(0)  # Remove the oldest transfer if frequency exceeds the limit
        self.transfers.append({'amount': amount, 'date': self.get_current_date()})
        self.save()

    def get_current_date(self):
        from datetime import datetime
        return datetime.now()

    def get_transfer_summary(self):
        return self.transfers

    def is_transfer_allowed(self, amount):
        """ Check if the transfer is allowed based on frequency and amount. """
        if len(self.transfers) >= self.max_frequency:
            last_transfer = self.transfers[-1]
            if last_transfer['amount'] == amount:  # Example condition
                print("Transfer not allowed due to frequency restrictions.")
                return False
        return True


# FundTransfer model to handle UPI-based transfers
class FundTransfer(models.Model):
    sender = models.ForeignKey(User, related_name='sent_funds', on_delete=models.CASCADE)
    receiver_phone_number = models.CharField(max_length=15)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transfer_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Transfer from {self.sender.username} to phone number {self.receiver_phone_number}"

    def perform_transfer(self):
        """Performs the fund transfer using UPI and updates balances."""
        if self.sender.userprofile.phone_number == self.receiver_phone_number:
            raise ValueError("Sender and receiver cannot be the same")

        # Find receiver user by phone number (UPI ID)
        try:
            receiver = User.objects.get(userprofile__phone_number=self.receiver_phone_number)
        except User.DoesNotExist:
            raise ValueError("Receiver with the provided phone number does not exist.")

        # Perform transfer within an atomic block to ensure all changes are committed
        with transaction.atomic():
            sender_balance = self.sender.userprofile.balance
            receiver_balance = receiver.userprofile.balance

            # Check if the sender has enough balance
            if sender_balance < self.amount:
                raise ValueError("Insufficient balance")

            # Deduct from sender and add to receiver
            self.sender.userprofile.balance -= self.amount
            receiver.userprofile.balance += self.amount

            # Save the updated user profiles
            self.sender.userprofile.save()
            receiver.userprofile.save()

            # Create transaction records
            Transaction.objects.create(
                user=self.sender,
                amount=self.amount,
                description=f"Fund Transfer to {receiver.username}",
                transaction_type='fund_transfer'
            )

            Transaction.objects.create(
                user=receiver,
                amount=self.amount,
                description=f"Fund Transfer from {self.sender.username}",
                transaction_type='fund_transfer'
            )

            # Update frequent transfer tracker only after ensuring the transfer is allowed
            frequent_transfer, created = FrequentTrans.objects.get_or_create(sender=self.sender, receiver=receiver)

            # Check if the transfer is allowed based on frequency
            if frequent_transfer.is_transfer_allowed(self.amount):
                frequent_transfer.add_transfer(self.amount)
            else:
                raise ValueError("Transfer frequency limit exceeded.")

class Balance(models.Model):
    user = models.OneToOneField(UserProfile, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    # other fields as needed

# CIBIL model to manage CIBIL score of the user
class CIBIL(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    score = models.DecimalField(max_digits=3, decimal_places=0, default=0)

    def __str__(self):
        return f"{self.user.username}'s CIBIL Score"

    def update_cibil(self):
        """Update CIBIL score based on user actions."""
        successful_loans = self.user.loans.filter(repaid=True).count()
        self.score += successful_loans * 10

        unpaid_bills = self.user.billpayment_set.filter(paid=False).count()
        self.score -= unpaid_bills * 5

        deposits = self.user.transactions.filter(transaction_type='deposit').count()
        self.score += deposits * 2

        # Prevent the score from exceeding limits
        self.score = max(300, min(900, self.score))
        self.save()
