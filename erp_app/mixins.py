# erp_app/mixins.py
from django.contrib.auth.mixins import UserPassesTestMixin
from django.utils.decorators import method_decorator
from django.contrib.auth.decorators import user_passes_test

class SuperuserRequiredMixin(UserPassesTestMixin):
    """Mixin to restrict access to superusers only."""
    def test_func(self):
        return self.request.user.is_superuser