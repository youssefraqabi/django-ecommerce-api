from django.urls import path

from .views import (
    RegisterView,
    LoginView,
    RefreshTokenView,
    UserProfileView,
)


urlpatterns = [
    path(
        "register/",
        RegisterView.as_view(),
        name="user-register",
    ),
    path(
        "login/",
        LoginView.as_view(),
        name="token_obtain_pair",
    ),
    path(
        "token/refresh/",
        RefreshTokenView.as_view(),
        name="token_refresh",
    ),
    path(
        "profile/",
        UserProfileView.as_view(),
        name="user-profile",
    ),
]