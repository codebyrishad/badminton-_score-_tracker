from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import FormView

from .forms import EmailAuthenticationForm, RegisterForm


class RegisterView(FormView):
    template_name = "authentication/register.html"
    form_class = RegisterForm
    success_url = reverse_lazy("login")

    def form_valid(self, form):
        form.save()
        return super().form_valid(form)


class RoleAwareLoginView(LoginView):
    template_name = "authentication/login.html"
    redirect_authenticated_user = True
    authentication_form = EmailAuthenticationForm

    def get_success_url(self):
        user = self.request.user
        if user.is_app_admin:
            return "/admin/"
        return "/player/"


class AppLogoutView(LogoutView):
    next_page = "login"


def home_redirect(request):
    if not request.user.is_authenticated:
        return redirect("login")
    if request.user.is_app_admin:
        return redirect("admin-dashboard")
    return redirect("player-dashboard")
