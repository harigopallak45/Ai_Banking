from django.contrib import admin
from django.contrib.auth.models import User  # Using the default User model
from .models import (
    UserProfile, Transaction, FrequentTrans, Loan, FixedDeposit,
    FundTransfer, BillPayment, Balance, CIBIL
)

from django.contrib import admin
from .models import UserProfile

class UserProfileAdmin(admin.ModelAdmin):
    # Display user, phone number, address, current balance, and UPI
    list_display = ('user', 'phone_number', 'address', 'current_balance', 'upi_id')
    # Search by username, phone number, and UPI
    search_fields = ('user__username', 'phone_number', 'upi')
    # Filter by user
    list_filter = ('user',)
    # Ordering by user
    ordering = ('user',)

    # Custom form fields to include UPI
    fieldsets = (
        (None, {
            'fields': ('user', 'phone_number', 'address', 'current_balance', 'upi_id')
        }),
    )

admin.site.register(UserProfile, UserProfileAdmin)


# Custom Transaction Admin
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'description', 'date')
    search_fields = ('user__username', 'description')
    list_filter = ('date', 'user')
    ordering = ('-date',)
    fieldsets = (
        (None, {
            'fields': ('user', 'amount', 'description', 'date')
        }),
    )

admin.site.register(Transaction, TransactionAdmin)

# Custom FrequentTrans Admin
class FrequentTransAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'transfers')
    search_fields = ('sender__username', 'receiver__username')
    list_filter = ('sender', 'receiver')
    ordering = ('-transfers',)
    fieldsets = (
        (None, {
            'fields': ('sender', 'receiver', 'amount', 'transfers')
        }),
    )

admin.site.register(FrequentTrans, FrequentTransAdmin)

# Custom Loan Admin
class LoanAdmin(admin.ModelAdmin):
    list_display = ('user', 'loan_type', 'amount', 'loan_date')
    search_fields = ('user__username', 'loan_type')
    list_filter = ('loan_type', 'user')
    ordering = ('-loan_date',)
    fieldsets = (
        (None, {
            'fields': ('user', 'loan_type', 'amount', 'loan_date')
        }),
    )

admin.site.register(Loan, LoanAdmin)

# Custom FixedDeposit Admin
class FixedDepositAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'duration')
    search_fields = ('user__username', 'duration')
    list_filter = ('duration',)
    ordering = ('user',)
    fieldsets = (
        (None, {
            'fields': ('user', 'amount', 'duration')
        }),
    )

admin.site.register(FixedDeposit, FixedDepositAdmin)

class FundTransferAdmin(admin.ModelAdmin):
    # Display sender, receiver's phone number, amount, and transfer date
    list_display = ('sender', 'get_receiver', 'amount', 'transfer_date')
    # Search by sender username, receiver phone number, and amount
    search_fields = ('sender__username', 'receiver_phone_number', 'amount')
    # Filter by transfer date
    list_filter = ('transfer_date',)
    # Order by most recent transfer
    ordering = ('-transfer_date',)

    # Custom method to show the receiver's name (or phone number in case it's UPI)
    def get_receiver(self, obj):
        try:
            # Try fetching the receiver user from the phone number
            receiver = User.objects.get(userprofile__phone_number=obj.receiver_phone_number)
            return receiver.username
        except User.DoesNotExist:
            return obj.receiver_phone_number  # fallback to phone number if no user found

    get_receiver.short_description = 'Receiver'  # Customize the column name

# Register the model with the custom admin
admin.site.register(FundTransfer, FundTransferAdmin)

# Custom BillPayment Admin
class BillPaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'bill_type', 'amount', 'payment_date', 'paid')
    search_fields = ('user__username', 'bill_type')
    list_filter = ('paid', 'payment_date', 'user')
    ordering = ('-payment_date',)

admin.site.register(BillPayment, BillPaymentAdmin)

# Custom User Admin (Using the default User model)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    list_filter = ('is_active', 'is_staff', 'date_joined')
    ordering = ('-date_joined',)
    fieldsets = (
        (None, {
            'fields': ('username', 'first_name', 'last_name', 'email', 'password')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')
        }),
        ('Important dates', {
            'fields': ('last_login', 'date_joined')
        }),
    )

# Register the User model using the custom admin if needed
admin.site.unregister(User)  # Unregister the default User model if necessary
# admin.site.register(User, CustomUserAdmin)  # Register the default User model

# Custom Balance Admin
class BalanceAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount')  # Assuming 'amount' is the actual field name
    search_fields = ('user__username',)
    list_filter = ('user',)
    ordering = ('user',)
    fieldsets = (
        (None, {
            'fields': ('user', 'amount')  # 'amount' instead of 'balance'
        }),
    )

admin.site.register(Balance, BalanceAdmin)

# Custom CIBIL Admin
class CIBILAdmin(admin.ModelAdmin):
    list_display = ('user', 'score')
    search_fields = ('user__username',)
    list_filter = ('score',)
    ordering = ('-score',)
    fieldsets = (
        (None, {
            'fields': ('user', 'score')
        }),
    )

admin.site.register(CIBIL, CIBILAdmin)
