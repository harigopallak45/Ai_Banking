from django.urls import path
from . import views
from .views import add_transaction, TransactionAPIView

urlpatterns = [
    path('', views.index, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('start-chat/', views.start_chat, name='start_chat'),
    path('add-transaction/', views.add_transaction, name='add_transaction'),
    path('api/transactions/', TransactionAPIView.as_view(), name='transaction_api'),
    path('transactions/', views.transaction_history, name='transaction_history'),  # updated to correct view
    path('chat/', views.start_chat, name='start_chat'),
    path('handle-query/', views.handle_user_query, name='handle_user_query'),
    path('balance/', views.balance_view, name='balance_view'),  # updated to use the correct view name
    path('logout/', views.user_logout, name='logout'),
    path('get_user_data/', views.get_user_data, name='get_user_data'),
    path('get_balance/', views.get_balance, name='get_balance'),
    path('balance/', views.get_balance, name='get_balance'),
    path('transaction/', views.create_transaction, name='create_transaction'),
    path('cibil/', views.update_cibil, name='update_cibil'),
    path('chat/', views.handle_user_query, name='handle_user_query'),
    path('start-chat/', views.start_chat, name='start_chat'),
]
