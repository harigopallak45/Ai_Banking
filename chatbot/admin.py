from django.contrib import admin
from .models import UserProfile, Transaction, FrequentTransfer, Loan, FixedDeposit, FundTransfer, BillPayment, CustomUser

# Custom UserProfile Admin
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'address', 'current_balance')
    search_fields = ('user__username', 'phone_number')
    list_filter = ('user',)
    ordering = ('user',)
    readonly_fields = ('user',)  # Prevent editing of the user field
    fieldsets = (
        (None, {
            'fields': ('user', 'phone_number', 'address', 'current_balance')
        }),
    )

admin.site.register(UserProfile, UserProfileAdmin)


# Custom Transaction Admin
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'description', 'date')
    search_fields = ('user__username', 'description')
    list_filter = ('date', 'user')
    ordering = ('-date',)
    readonly_fields = ('user', 'amount', 'description', 'date')  # Fields to be displayed as readonly
    fieldsets = (
        (None, {
            'fields': ('user', 'amount', 'description', 'date')
        }),
    )

admin.site.register(Transaction, TransactionAdmin)


# Custom FrequentTransfer Admin
class FrequentTransferAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipient_name', 'amount')
    search_fields = ('user__username', 'recipient_name')
    list_filter = ('user',)
    ordering = ('user',)
    readonly_fields = ('user', 'recipient_name', 'amount')  # Marking the fields as readonly
    fieldsets = (
        (None, {
            'fields': ('user', 'recipient_name', 'amount')
        }),
    )

admin.site.register(FrequentTransfer, FrequentTransferAdmin)


# Custom Loan Admin
class LoanAdmin(admin.ModelAdmin):
    list_display = ('user', 'loan_type', 'amount', 'loan_date')
    search_fields = ('user__username', 'loan_type')
    list_filter = ('loan_type', 'user')
    ordering = ('-loan_date',)
    readonly_fields = ('user', 'loan_type', 'amount', 'loan_date')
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
    readonly_fields = ('user', 'amount', 'duration')
    fieldsets = (
        (None, {
            'fields': ('user', 'amount', 'duration')
        }),
    )

admin.site.register(FixedDeposit, FixedDepositAdmin)


# Custom FundTransfer Admin
class FundTransferAdmin(admin.ModelAdmin):
    list_display = ('sender', 'receiver', 'amount', 'transfer_date')
    search_fields = ('sender__username', 'receiver__username', 'amount')
    list_filter = ('transfer_date',)
    ordering = ('-transfer_date',)

admin.site.register(FundTransfer, FundTransferAdmin)


# Custom BillPayment Admin
class BillPaymentAdmin(admin.ModelAdmin):
    list_display = ('user', 'bill_type', 'amount', 'payment_date', 'paid')
    search_fields = ('user__username', 'bill_type')
    list_filter = ('paid', 'payment_date', 'user')
    ordering = ('-payment_date',)

admin.site.register(BillPayment, BillPaymentAdmin)


# Custom User Admin
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_active', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    list_filter = ('is_active', 'is_staff', 'date_joined')
    ordering = ('-date_joined',)
    readonly_fields = ('last_login', 'date_joined')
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

admin.site.register(CustomUser, CustomUserAdmin)
