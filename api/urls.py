from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers

from .views import (
    CommentViewSet,
    IssueViewSet,
    LoginView,
    ProjectContributorViewSet,
    ProjectViewSet,
    SignupView,
    UserProfileView,
)

router = DefaultRouter()
router.register("projects", ProjectViewSet, basename="project")

projects_router = routers.NestedDefaultRouter(router, "projects", lookup="project")
projects_router.register("users", ProjectContributorViewSet, basename="project-users")
projects_router.register("issues", IssueViewSet, basename="project-issues")

issues_router = routers.NestedDefaultRouter(
    projects_router, "issues", lookup="issue"
)
issues_router.register("comments", CommentViewSet, basename="issue-comments")

urlpatterns = [
    path("signup/", SignupView.as_view(), name="signup"),
    path("login/", LoginView.as_view(), name="login"),
    path("users/me/", UserProfileView.as_view(), name="user-profile"),
    path("", include(router.urls)),
    path("", include(projects_router.urls)),
    path("", include(issues_router.urls)),
]
