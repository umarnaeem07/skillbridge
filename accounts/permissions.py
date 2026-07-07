from rest_framework.permissions import BasePermission

from accounts.models import User


class IsCustomer(BasePermission):

    message = "Only customers can perform this action."

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.role == User.Role.CUSTOMER
        )
    
class IsWorker(BasePermission):

    message = "Only workers can perform this action."

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.role == User.Role.WORKER
        )