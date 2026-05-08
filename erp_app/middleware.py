from django.shortcuts import redirect
from django.urls import reverse
from django.contrib.auth.views import redirect_to_login


class SessionTimeoutMiddleware:
    """Middleware to redirect expired sessions to login page"""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Skip for login, logout, and static URLs
        excluded_paths = ['/login/', '/logout/', '/static/', '/admin/']

        for path in excluded_paths:
            if request.path.startswith(path):
                return self.get_response(request)

        # If user is not authenticated and trying to access protected page
        if not request.user.is_authenticated and not request.path.startswith('/login/'):
            return redirect_to_login(request.get_full_path())

        response = self.get_response(request)
        return response