from rest_framework.permissions import BasePermission


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        role = getattr(getattr(request.user, 'profile', None), 'role', None) or getattr(request.user, 'role', None)
        return bool(request.user and request.user.is_authenticated and (role == 'admin' or request.user.is_staff))
