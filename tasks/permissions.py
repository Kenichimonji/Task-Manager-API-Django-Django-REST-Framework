from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """Permite el acceso al objeto solo si pertenece al usuario autenticado."""

    def has_object_permission(self, request, view, obj) -> bool:
        return obj.owner_id == request.user.id
