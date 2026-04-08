from django.http import HttpResponseForbidden
from django.utils.deprecation import MiddlewareMixin


class AdminRequired(MiddlewareMixin):
    def process_view(self, request, view_func, view_args, view_kwargs):
        if not getattr(view_func, "admin_required", False):
            return None

        if not request.user.is_authenticated:
            return HttpResponseForbidden("No autenticado")

        if request.user.role != "ADMIN":
            return HttpResponseForbidden(
                "Acceso denegado. Se requiere rol de administrador."
            )

        return None
