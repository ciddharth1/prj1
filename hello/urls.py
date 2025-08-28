from django.urls import path
from hello import views
from hello.payment_views import create_payment_intent, payment_success, donation_success, donate_money as donate_money_view

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("donate-money/", donate_money_view, name="donate_money"),
    path("create-payment-intent/", create_payment_intent, name="create_payment_intent"),
    path("payment-success/", payment_success, name="payment_success"),
    path("donation-success/", donation_success, name="donation_success"),
    path("log/", views.log_message, name="log"),
]
