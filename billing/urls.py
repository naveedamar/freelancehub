from django.urls import path
from . import views

urlpatterns = [
    path("", views.invoices, name="invoices"),
    path("new/", views.builder, name="new_invoice"),
    path("<int:pk>/", views.detail, name="invoice"),
    path("<int:pk>/edit/", views.builder, name="edit_invoice"),
    path("<int:pk>/pay/", views.pay, name="pay"),
    path("payments/", views.history, name="payments"),
]
