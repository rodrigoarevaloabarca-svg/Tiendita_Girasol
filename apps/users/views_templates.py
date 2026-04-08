from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.generic import TemplateView


class RegisterTemplateView(TemplateView):
    template_name = "users/register.html"


class LoginTemplateView(TemplateView):
    template_name = "users/login.html"


@method_decorator(login_required(login_url="/account/login/"), name="dispatch")
class ProfileTemplateView(TemplateView):
    template_name = "users/profile.html"


def logout_view(request):
    response = redirect("/")
    response.set_cookie(
        key="access_token",
        value="",
        max_age=0,
        expires="Thu, 01 Jan 1970 00:00:00 GMT",
        httponly=True,
        samesite="Lax",
        path="/",
    )
    response.set_cookie(
        key="refresh_token",
        value="",
        max_age=0,
        expires="Thu, 01 Jan 1970 00:00:00 GMT",
        httponly=True,
        samesite="Lax",
        path="/",
    )
    return response
