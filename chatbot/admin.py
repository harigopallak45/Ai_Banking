from django.contrib import admin
from .models import UserProfile, Transaction, FrequentTransfer, Loan, FixedDeposit, FundTransfer, BillPayment, CustomUser


# Custom UserProfile Admin
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'address', 'current_balance')
    search_fields = ('user__username', 'phone_number')
    list_filter = ('user',)

admin.site.register(UserProfile, UserProfileAdmin)


# Custom Transaction Admin
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'description', 'date')
    search_fields = ('user__username', 'description')
    list_filter = ('date', 'user')
    ordering = ('-date',)

admin.site.register(Transaction, TransactionAdmin)


# Custom FrequentTransfer Admin
class FrequentTransferAdmin(admin.ModelAdmin):
    list_display = ('user', 'recipient_name', 'amount')
    search_fields = ('user__username', 'recipient_name')
    list_filter = ('user',)

admin.site.register(FrequentTransfer, FrequentTransferAdmin)


# Custom Loan Admin
class LoanAdmin(admin.ModelAdmin):
    list_display = ('user', 'loan_type', 'amount', 'loan_date')
    search_fields = ('user__username', 'loan_type')
    list_filter = ('loan_type', 'user')

admin.site.register(Loan, LoanAdmin)


# Custom FixedDeposit Admin
class FixedDepositAdmin(admin.ModelAdmin):
    list_display = ('user', 'amount', 'duration')
    search_fields = ('user__username', 'duration')
    list_filter = ('duration',)

admin.site.register(FixedDeposit, FixedDepositAdmin)
