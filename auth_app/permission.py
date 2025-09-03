from rest_framework.permissions import BasePermission


class IsTaskAuthorOrReadOnly(BasePermission):
    """
    Custom permission to only allow authors of a task to edit it.
    """

    def has_object_permission(self, request, view, obj):
        # permissions are only allowed to the author of the task.
        return obj.author == request.user
