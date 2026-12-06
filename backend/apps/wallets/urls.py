from django.urls import path

from .views import (
    PaymentMethodDetailView,
    PaymentMethodsView,
    WalletDepositView,
    WalletDetailView,
    WalletMovementsView,
    WalletWithdrawalChallengeView,
    WalletWithdrawView,
)

urlpatterns = [
    path("", WalletDetailView.as_view(), name="wallet-detail"),
    path("deposit/", WalletDepositView.as_view(), name="wallet-deposit"),
    path(
        "withdraw/challenge/",
        WalletWithdrawalChallengeView.as_view(),
        name="wallet-withdraw-challenge",
    ),
    path("withdraw/", WalletWithdrawView.as_view(), name="wallet-withdraw"),
    path("payment-methods/", PaymentMethodsView.as_view(), name="payment-methods"),
    path(
        "payment-methods/<int:pk>/", PaymentMethodDetailView.as_view(), name="payment-method-detail"
    ),
    path("movements/", WalletMovementsView.as_view(), name="wallet-movements"),
]
