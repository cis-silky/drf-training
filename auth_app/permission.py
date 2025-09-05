from rest_framework.permissions import BasePermission, SAFE_METHODS


class TaskPermission(BasePermission):
    """
    - Admin can edit/delete any task
    - Normal user can only edit/delete their own tasks
    - View permissions handled by DjangoModelPermissions
    """

    def has_object_permission(self, request, view, obj):

        # Admins can do anything
        if request.user.groups.filter(name="admin").exists():
            return True

        # Users can only edit/delete their own tasks
        return obj.author == request.user
