# fraud_detection.py
from datetime import timedelta
from .models import Transaction


def detect_fraud(user):
    # Check if there are multiple large transactions in a short period
    recent_transactions = Transaction.objects.filter(
        user=user,
        date__gte=datetime.now() - timedelta(hours=1)
    )

    large_transactions = [t for t in recent_transactions if t.amount > 10000]

    if len(large_transactions) > 2:
        # Send fraud alert
        send_fraud_alert(user)


def send_fraud_alert(user):
    # Send an email or SMS about potential fraud
    pass
