from django.urls import path
from . import views
from .views import add_transaction, TransactionAPIView

urlpatterns = [
    path('', views.index, name='home'),  # Home page or main entry point
    path('register/', views.register, name='register'),  # User registration
    path('login/', views.user_login, name='login'),  # User login
    path('logout/', views.user_logout, name='logout'),  # User logout
    path('dashboard/', views.dashboard, name='dashboard'),  # User dashboard
    path('start-chat/', views.start_chat, name='start_chat'),
    # Start chat URL (this will resolve 'chat' on your home page)
    path('transaction/', add_transaction, name='add_transaction'),  # Adding transaction
    path('api/transactions/', TransactionAPIView.as_view(), name='transaction_api'),  # Transaction API endpoint
    path('transactions/', views.transaction_history, name='transaction_history'),  # View transaction history
    path('handle-query/', views.handle_user_query, name='handle_user_query'),  # Handle user query
    path('get_user_data/', views.get_user_data, name='get_user_data'),  # Fetch user data
    path('get_balance/', views.get_balance, name='get_balance'),  # Get balance endpoint
    path('cibil/', views.update_cibil, name='update_cibil'),  # Update CIBIL score

    # Uncomment the following path if you need it
    # path('transaction/', views.create_transaction, name='create_transaction'),  # Create transaction endpoint (optional)
]
