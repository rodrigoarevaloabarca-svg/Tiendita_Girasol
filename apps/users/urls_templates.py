from django.urls import path
from .views_templates import (
    RegisterTemplateView,
    LoginTemplateView,
    ProfileTemplateView,
    logout_view,
)

urlpatterns = [
    path("register/", RegisterTemplateView.as_view(), name="user_register"),
    path("login/", LoginTemplateView.as_view(), name="user_login"),
    path("profile/", ProfileTemplateView.as_view(), name="user_profile"),
    path("logout/", logout_view, name="user_logout"),
]
