from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import (
    AddressDetailView, 
    AddressListCreateView, 
    RegistrationView, 
    UserProfileView
)

urlpatterns = [
    path("auth/login/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    path("auth/register/", RegistrationView.as_view(), name="register"),
    path("accounts/me/", UserProfileView.as_view(), name="account-profile"),
    path("accounts/addresses/", AddressListCreateView.as_view(), name="address-list"),
    path("accounts/addresses/<int:pk>/", AddressDetailView.as_view(), name="address-detail"),
]
