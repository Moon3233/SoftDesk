from rest_framework import permissions

from .models import Comment, Issue


def user_is_project_contributor(user, project):
    return project.contributors.filter(pk=user.pk).exists()


def get_resource_project(obj):
    if isinstance(obj, Comment):
        return obj.issue.project
    if isinstance(obj, Issue):
        return obj.project
    return obj


class IsProjectContributor(permissions.BasePermission):
    """Accès réservé aux contributeurs du projet parent."""

    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated

    def has_object_permission(self, request, view, obj):
        return user_is_project_contributor(
            request.user, get_resource_project(obj)
        )


class IsAuthorOrReadOnly(permissions.BasePermission):
    """Lecture pour les contributeurs, écriture réservée à l'auteur."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return user_is_project_contributor(
                request.user, get_resource_project(obj)
            )
        return obj.author_id == request.user.id
