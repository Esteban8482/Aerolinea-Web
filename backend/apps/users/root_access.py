"""Default-deny ROOT boundary, independent of view-specific permissions and guest tokens."""

from django.http import JsonResponse
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import GenericAPIView as DRFGenericAPIView
from rest_framework.views import APIView as DRFAPIView

ROOT_ACCESS = {
    "apps.users.auth_views.LoginView": {"POST"},
    "apps.users.auth_views.RecoveryRequestView": {"POST"},
    "apps.users.auth_views.ResetPasswordView": {"POST"},
    "apps.users.auth_views.LogoutView": {"POST"},
    "apps.users.auth_views.SessionView": {"GET"},
    "apps.users.auth_views.SessionActivityView": {"POST"},
    "apps.users.views.CsrfView": {"GET"},
    "apps.users.views.ProfileView": {"GET"},
    "apps.users.administration_views.RootPasswordView": {"POST"},
    "apps.users.administration_views.AdministratorsView": {"GET", "POST"},
    "apps.users.administration_views.AdministratorDetailView": {"GET", "PATCH"},
    "apps.users.administration_views.AdministratorStatusView": {"POST"},
    "apps.users.administration_views.AdministratorPasswordChangeView": {"POST"},
    "config.views.HealthCheckView": {"GET"},
}


def root_allowed(view, method):
    cls = view if isinstance(view, type) else type(view)
    return method in ROOT_ACCESS.get(f"{cls.__module__}.{cls.__name__}", set())


def prohibited(user, view, method):
    return user.is_authenticated and user.role == "ROOT" and not root_allowed(view, method)


class RootBoundary:
    def initial(self, request, *args, **kwargs):
        if prohibited(request.user, self, request.method):
            raise PermissionDenied(
                "ROOT solo puede gestionar administradores y su propia seguridad."
            )
        return super().initial(request, *args, **kwargs)


class APIView(RootBoundary, DRFAPIView):
    pass


class GenericAPIView(RootBoundary, DRFGenericAPIView):
    pass


class RootAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, callback, args, kwargs):
        cls = getattr(callback, "cls", type(None))
        if request.path.startswith("/api/") and prohibited(request.user, cls, request.method):
            return JsonResponse(
                {
                    "code": "permission_denied",
                    "message": "ROOT solo puede gestionar administradores y su propia seguridad.",
                    "details": {},
                },
                status=403,
            )
