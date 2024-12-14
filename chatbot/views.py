import hashlib
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.http import JsonResponse
from .forms import RegistrationForm, TransactionForm, TransferForm
from .models import UserProfile, Transaction, FrequentTrans, Loan, FixedDeposit, FundTransfer, BillPayment, Balance, CIBIL
from .serializers import TransactionSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .ml_utils.nlp_utils import predict_intent
from decimal import Decimal
from django.contrib.auth.models import User

# Home page view
def index(request):
    return render(request, 'chatbot/home.html')

# User Registration
def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            # Save the user and create a profile
            user = form.save()

            # Extract phone number from form's cleaned data
            phone_number = form.cleaned_data.get('phone_number')

            # Generate UPI ID (use phone number for UPI if preferred)
            upi_id = f"{phone_number}@bankapp"

            # Create a UserProfile only if it doesn't exist (avoids IntegrityError)
            profile, created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'phone_number': phone_number,
                    'upi_id': upi_id,
                    'current_balance': 0.0
                }
            )

            if created:
                messages.success(request, f'Registration successful! Your UPI ID is {upi_id}')
            else:
                messages.warning(request, 'Profile already exists for this user.')

            return redirect('login')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegistrationForm()

    return render(request, 'chatbot/register.html', {'form': form})


# User Login
def user_login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        # Use Django's built-in authenticate method
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password. Please try again.")
            return redirect('login')

    return render(request, 'chatbot/login.html')

# User Logout
def user_logout(request):
    logout(request)
    return redirect('home')


@login_required
def dashboard(request):
    user = request.user
    user_profile = UserProfile.objects.filter(user=user).first()

    if user_profile is None:
        messages.warning(request, "No profile found for your account. Please update your profile.")
        user_profile = UserProfile.objects.create(user=user)

    # Use user_profile instead of user for Balance lookup
    try:
        current_balance = Balance.objects.get(user=user_profile).amount
    except Balance.DoesNotExist:
        current_balance = "No balance available"

    # Fetch the user's last 5 transactions
    transactions = Transaction.objects.filter(user=user).order_by('-date')[:5]

    # Fetch frequent transfers where the user is either the sender or receiver
    frequent_transfers = FrequentTrans.objects.filter(
        sender=user
    ).union(FrequentTrans.objects.filter(receiver=user))

    loans = Loan.objects.filter(user=user)
    fixed_deposits = FixedDeposit.objects.filter(user=user)

    context = {
        'user': user,
        'current_balance': current_balance,
        'transactions': transactions,
        'frequent_transfers': frequent_transfers,
        'loans': loans,
        'fixed_deposits': fixed_deposits,
    }
    return render(request, 'chatbot/dashboard.html', context)

# Add a transaction
@login_required
def add_transaction(request):
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            transaction.save()
            return redirect('dashboard')
    else:
        form = TransactionForm()
    return render(request, 'add_transaction.html', {'form': form})

# Transaction API View
class TransactionAPIView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        serializer = TransactionSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Pay Bill (Updated logic to handle transactions)
@login_required
def pay_bill(request):
    if request.method == 'POST':
        bill_type = request.POST.get('bill_type')
        amount = Decimal(request.POST.get('amount'))
        # Get the user's current balance from the Balance model
        user_profile = UserProfile.objects.get(user=request.user)
        current_balance = user_profile.current_balance
        if current_balance >= amount:
            # Create BillPayment record
            BillPayment.objects.create(user=request.user, bill_type=bill_type, amount=amount, paid=True)
            # Create a Transaction record for the bill payment
            Transaction.objects.create(user=request.user, amount=-amount, description=f"Bill payment for {bill_type}")
            # Update the balance
            user_profile.current_balance -= amount
            user_profile.save()
            return redirect('payment_history')  # Redirect to a page showing payment history
        else:
            return render(request, 'error.html', {'message': 'Insufficient balance'})
    return render(request, 'pay_bill.html')

# Handle User Query (from chatbot form)
@login_required
def handle_user_query(request):
    if request.method == 'POST':
        query = request.POST.get('query')
        intent = predict_intent(query)
        return JsonResponse({'intent': intent})
    return render(request, 'query_form.html')

# Chatbot Response Based on Query
def chatbot_response(query, user_name, user_balance):
    intent = predict_intent(query)
    responses = {
        'balance_inquiry': f"Hi {user_name}, your current balance is ${user_balance}. How can I assist further?",
        'transaction_history': f"Hi {user_name}, here are your recent transactions. Would you like more details?",
        'fund_transfer': f"Hi {user_name}, you can transfer funds from your account with balance ${user_balance}. Shall we proceed?",
        'loan_inquiry': f"Hi {user_name}, based on your balance of ${user_balance}, we can assist you with a loan inquiry.",
    }
    return responses.get(intent, f"Hi {user_name}, I didn't quite understand that. Could you rephrase?")

@login_required
def transfer_money(request):
    if request.method == 'POST':
        recipient = request.POST.get('recipient') or request.POST.get('mobile_number')
        amount = float(request.POST.get('amount'))
        # Validate the amount
        if amount <= 0:
            messages.error(request, "Amount must be positive.")
            return redirect('dashboard')
        if recipient == request.user.username:
            messages.error(request, "You cannot transfer funds to yourself.")
            return redirect('dashboard')
        sender = request.user
        try:
            sender_profile = UserProfile.objects.select_for_update().get(user=sender)
        except UserProfile.DoesNotExist:
            messages.error(request, "Sender profile not found.")
            return redirect('dashboard')
        if sender_profile.current_balance < amount:
            messages.error(request, "Insufficient balance.")
            return redirect('dashboard')
        try:
            recipient_user = User.objects.get(username=recipient)
            recipient_profile, created = UserProfile.objects.get_or_create(user=recipient_user)
        except User.DoesNotExist:
            messages.error(request, "Recipient not found.")
            return redirect('dashboard')
        # Proceed with the transfer
        sender_profile.current_balance -= amount
        recipient_profile.current_balance += amount
        sender_profile.save()
        recipient_profile.save()
        # Record the transfer in FundTransfer model
        FundTransfer.objects.create(sender=sender, receiver=recipient_user, amount=amount)
        messages.success(request, f"Transferred ₹{amount} to {recipient} successfully.")
        return redirect('dashboard')
    return render(request, 'chatbot/dashboard.html')

# View Transactions (with permissions)
@permission_required('banking_bot.can_view_transactions', raise_exception=True)
def view_transactions(request):
    try:
        # Fetch transactions for the logged-in user
        transactions = Transaction.objects.filter(user=request.user)
        transactions_list = list(transactions.values())
        return JsonResponse({'transactions': transactions_list})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

# Balance view
@login_required
def get_balance(request):
    user = request.user
    balance = Balance.objects.get(user=user)
    return JsonResponse({"balance": str(balance.balance)})

# CIBIL Score Update Logic (Store and retrieve score)
@login_required
def update_cibil(request):
    if request.method == "POST":
        data = request.POST
        score = data.get('score')
        user = request.user
        cibil, created = CIBIL.objects.get_or_create(user=user)
        cibil.score = score
        cibil.save()
        return JsonResponse({"message": "CIBIL score updated successfully"})
    cibil = CIBIL.objects.get(user=request.user)
    return JsonResponse({"cibil_score": cibil.score})

# Transaction History (with pagination or filtering)
@login_required
def transaction_history(request):
    user = request.user
    # Fetch transactions and paginate them if needed (optional)
    transactions = Transaction.objects.filter(user=user).order_by('-date')
    return render(request, 'transaction_history.html', {'transactions': transactions})

# Start Chat with Chatbot
@login_required
def start_chat(request):
    if request.user.is_authenticated:
        user_profile = UserProfile.objects.filter(user=request.user).first()
        context = {
            'user': request.user,
            'user_balance': user_profile.current_balance if user_profile else 0,
        }
        return render(request, 'chatbot/chat.html', context)
    messages.info(request, "Please log in to start chatting.")
    return redirect('login')

# Dashboard view with all processes integrated
@login_required
def dashboard_view(request):
    user = request.user
    # Fetch the last 5 transactions for the logged-in user
    transactions = Transaction.objects.filter(user=user).order_by('-date')[:5]
    # Fetch loans for the logged-in user
    loans = Loan.objects.filter(user=user)
    # Fetch fixed deposits for the logged-in user
    fixed_deposits = FixedDeposit.objects.filter(user=user)
    # Calculate current balance (based on deposits and withdrawals in transactions)
    balance = sum(transaction.amount for transaction in transactions if transaction.type == 'deposit') - \
              sum(transaction.amount for transaction in transactions if transaction.type == 'withdrawal')
    context = {
        'user': user,
        'transactions': transactions,
        'loans': loans,
        'fixed_deposits': fixed_deposits,
        'current_balance': balance,
    }
    return render(request, 'dashboard.html', context)

def create_transaction():
    return None

@login_required
def get_user_data(request):
    user = request.user
    try:
        user_profile = UserProfile.objects.get(user=user)
        current_balance = user_profile.current_balance
    except UserProfile.DoesNotExist:
        current_balance = 0  # Default value if no profile exists
    data = {
        'username': user.username,
        'current_balance': current_balance
    }
    return JsonResponse(data)