from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, permission_required
from .forms import RegistrationForm, TransactionForm, TransferForm
from django.contrib import messages
from django.contrib.auth.models import User
from .models import UserProfile, Transaction, FrequentTransfer, Loan, FixedDeposit, FundTransfer, BillPayment, CustomUser, Balance, CIBIL
from django.http import JsonResponse
from .serializers import TransactionSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from chatbot.ml_utils.nlp_utils import predict_intent
from decimal import Decimal
from transformers import BertTokenizer, TFAutoModelForSequenceClassification
import tensorflow as tf

# Home page view
def index(request):
    return render(request, 'chatbot/home.html')

# User Registration
def register(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            UserProfile.objects.create(user=user)
            messages.success(request, "Account created successfully! Please login.")
            return redirect('login')
    else:
        form = RegistrationForm()
    return render(request, 'chatbot/register.html', {'form': form})

# User Login
def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid credentials. Please try again.")
            return redirect('login')
    return render(request, 'chatbot/login.html')

# User Logout
def user_logout(request):
    logout(request)
    return redirect('home')

# Dashboard with User-Specific Data
@login_required
def dashboard(request):
    user = request.user
    user_profile = UserProfile.objects.filter(user=user).first()
    current_balance = user_profile.current_balance if user_profile else 0

    transactions = Transaction.objects.filter(user=user).order_by('-date')[:5]
    frequent_transfers = FrequentTransfer.objects.filter(user=user)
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

# Load the model and tokenizer once
tokenizer = BertTokenizer.from_pretrained('./banking_nlp_model')
model = TFAutoModelForSequenceClassification.from_pretrained('./banking_nlp_model')

# Function to predict intent using the fine-tuned model
def predict_intent_with_model(query):
    encodings = tokenizer(query, truncation=True, padding='max_length', max_length=32, return_tensors="tf")
    outputs = model(encodings)
    logits = outputs.logits
    predicted_class = tf.argmax(logits, axis=-1).numpy()[0]
    return predicted_class

# View for handling user query
def handle_query(request):
    if request.method == 'POST':
        query = request.POST.get('query')
        predicted_intent = predict_intent_with_model(query)
        # Fallback to fuzzy matching if model classification isn't confident
        intent, matched_query = get_intent_from_csv(query)

        return JsonResponse({'intent': intent, 'matched_query': matched_query, 'predicted_intent': predicted_intent})

    return render(request, 'chatbot/query_form.html')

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

# Pay Bill
@login_required
def pay_bill(request):
    if request.method == 'POST':
        bill_type = request.POST.get('bill_type')
        amount = Decimal(request.POST.get('amount'))

        sender_balance = Transaction.objects.filter(user=request.user).last().amount
        if sender_balance >= amount:
            BillPayment.objects.create(user=request.user, bill_type=bill_type, amount=amount, paid=True)
            Transaction.objects.create(user=request.user, amount=-amount, description=f"Bill payment for {bill_type}")
            return redirect('payment_history')
        else:
            return render(request, 'error.html', {'message': 'Insufficient balance'})

    return render(request, 'pay_bill.html')

# Transaction History
@login_required
def transaction_history(request):
    user = request.user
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

# Handle User Query (from chatbot form)
def handle_user_query(request):
    if request.method == 'POST':
        query = request.POST.get('query')
        intent = predict_intent(query)
        return JsonResponse({'intent': intent})

    return render(request, 'query_form.html')

# Transfer Funds (to another user)
@login_required
def transfer_funds(request):
    if request.method == 'POST':
        receiver_username = request.POST.get('receiver')
        amount = Decimal(request.POST.get('amount'))

        try:
            receiver = User.objects.get(username=receiver_username)
            sender_balance = Transaction.objects.filter(user=request.user).last().amount

            if sender_balance >= amount:
                Transaction.objects.create(user=request.user, amount=-amount, description="Fund transfer")
                Transaction.objects.create(user=receiver, amount=amount, description="Received transfer")
                FundTransfer.objects.create(sender=request.user, receiver=receiver, amount=amount)
                return redirect('transaction_history')
            else:
                return render(request, 'error.html', {'message': 'Insufficient balance'})
        except User.DoesNotExist:
            return render(request, 'error.html', {'message': 'Receiver not found'})

    return render(request, 'transfer_funds.html')

# View Transactions (with permissions)
@permission_required('banking_bot.can_view_transactions', raise_exception=True)
def view_transactions(request):
    try:
        transactions = Transaction.objects.filter(user=request.user)
        transactions_list = list(transactions.values())
        return JsonResponse({'transactions': transactions_list})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

# Balance view
@login_required
def balance_view(request):
    user = request.user
    user_profile = UserProfile.objects.filter(user=user).first()

    if user_profile is None:
        balance = 0
    else:
        balance = user_profile.current_balance

    return render(request, 'chatbot/balance.html', {'balance': balance})

# CIBIL score view (Store and retrieve score)
@login_required
def update_cibil(request):
    if request.method == "POST":
        data = request.POST
        score = data.get('score')
        user = request.user

        # Update or create CIBIL score
        cibil, created = CIBIL.objects.get_or_create(user=user)
        cibil.score = score
        cibil.save()

        return JsonResponse({"message": "CIBIL score updated successfully"})

    # GET request to retrieve CIBIL score
    cibil = CIBIL.objects.get(user=request.user)
    return JsonResponse({"cibil_score": cibil.score})
