from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404
from rest_framework import generics, status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView

from .models import Comment, Contributor, Issue, Project
from .permissions import IsAuthorOrReadOnly, IsProjectContributor
from .serializers import (
    CommentSerializer,
    ContributorCreateSerializer,
    IssueSerializer,
    ProjectSerializer,
    SignupSerializer,
    UserSerializer,
)

User = get_user_model()


class SignupView(generics.CreateAPIView):
    serializer_class = SignupSerializer
    permission_classes = [AllowAny]


class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]


class UserProfileView(generics.RetrieveUpdateDestroyAPIView):
    """RGPD : accès, rectification et droit à l'oubli."""

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated, IsProjectContributor, IsAuthorOrReadOnly]

    def get_queryset(self):
        return (
            Project.objects.filter(contributors=self.request.user)
            .select_related("author")
            .distinct()
        )

    def perform_create(self, serializer):
        project = serializer.save(author=self.request.user)
        Contributor.objects.create(user=self.request.user, project=project)


class ProjectContributorViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated, IsProjectContributor]

    def _get_project(self):
        return get_object_or_404(
            Project.objects.filter(contributors=self.request.user),
            pk=self.kwargs["project_pk"],
        )

    def list(self, request, project_pk=None):
        project = self._get_project()
        users = User.objects.filter(contributions__project=project)
        serializer = UserSerializer(users, many=True)
        return Response(serializer.data)

    def create(self, request, project_pk=None):
        project = self._get_project()
        serializer = ContributorCreateSerializer(
            data=request.data, context={"project": project}
        )
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        Contributor.objects.create(user=user, project=project)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)

    def destroy(self, request, project_pk=None, pk=None):
        project = self._get_project()
        if project.author_id == int(pk):
            return Response(
                {"detail": "L'auteur du projet ne peut pas être retiré."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        deleted, _ = Contributor.objects.filter(project=project, user_id=pk).delete()
        if not deleted:
            return Response(status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class IssueViewSet(viewsets.ModelViewSet):
    serializer_class = IssueSerializer
    permission_classes = [IsAuthenticated, IsProjectContributor, IsAuthorOrReadOnly]

    def get_queryset(self):
        return (
            Issue.objects.filter(
                project_id=self.kwargs["project_pk"],
                project__contributors=self.request.user,
            )
            .select_related("author", "assigned_to", "project")
            .distinct()
        )

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["project"] = get_object_or_404(
            Project.objects.filter(contributors=self.request.user),
            pk=self.kwargs["project_pk"],
        )
        return context

    def perform_create(self, serializer):
        project = get_object_or_404(
            Project.objects.filter(contributors=self.request.user),
            pk=self.kwargs["project_pk"],
        )
        serializer.save(author=self.request.user, project=project)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsProjectContributor, IsAuthorOrReadOnly]
    lookup_field = "id"

    def get_queryset(self):
        return (
            Comment.objects.filter(
                issue_id=self.kwargs["issue_pk"],
                issue__project_id=self.kwargs["project_pk"],
                issue__project__contributors=self.request.user,
            )
            .select_related("author", "issue", "issue__project")
            .distinct()
        )

    def perform_create(self, serializer):
        issue = get_object_or_404(
            Issue.objects.filter(
                pk=self.kwargs["issue_pk"],
                project_id=self.kwargs["project_pk"],
                project__contributors=self.request.user,
            )
        )
        serializer.save(author=self.request.user, issue=issue)
