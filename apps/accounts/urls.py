from django.urls import path

from .views import AppLogoutView, RegisterView, RoleAwareLoginView

urlpatterns = [
    path("login/", RoleAwareLoginView.as_view(), name="login"),
    path("register/", RegisterView.as_view(), name="register"),
    path("logout/", AppLogoutView.as_view(), name="logout"),
]
