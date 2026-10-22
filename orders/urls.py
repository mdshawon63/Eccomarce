
from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("checkout/", views.checkout, name="checkout"),
    path("history/", views.order_history, name="order_history"),

    path("payment/page/", views.payment_page, name="payment_page"),
    path("payment/start/", views.payment_start, name="payment_start"),
    path("payment/success/", views.payment_success, name="payment_success"),
    path("payment/fail/", views.payment_fail, name="payment_fail"),
    path("payment/cancel/", views.payment_cancel, name="payment_cancel"),
    path("payment/ipn/", views.payment_ipn, name="payment_ipn"),

    path("demo-payment/", views.demo_payment, name="demo_payment"),
    path(
        "demo-payment/success/",
        views.demo_payment_success,
        name="demo_payment_success",
    ),
    path(
        "demo-payment/cancel/",
        views.demo_payment_cancel,
        name="demo_payment_cancel",
    ),
]
