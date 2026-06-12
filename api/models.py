import uuid

from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from django.db import models


class User(AbstractUser):
    age = models.PositiveSmallIntegerField(validators=[MinValueValidator(15)])
    phone = models.CharField(max_length=20, blank=True)
    can_be_contacted = models.BooleanField(default=False)
    can_data_be_shared = models.BooleanField(default=False)

    REQUIRED_FIELDS = ["age"]

    class Meta:
        ordering = ["username"]


class Project(models.Model):
    class ProjectType(models.TextChoices):
        BACK_END = "Back-end", "Back-end"
        FRONT_END = "Front-end", "Front-end"
        IOS = "iOS", "iOS"
        ANDROID = "Android", "Android"

    title = models.CharField(max_length=128)
    description = models.TextField(blank=True)
    project_type = models.CharField(max_length=20, choices=ProjectType.choices)
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="authored_projects"
    )
    created_time = models.DateTimeField(auto_now_add=True)
    contributors = models.ManyToManyField(
        User, through="Contributor", related_name="projects"
    )

    class Meta:
        ordering = ["-created_time"]


class Contributor(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="contributions")
    project = models.ForeignKey(
        Project, on_delete=models.CASCADE, related_name="project_contributors"
    )

    class Meta:
        unique_together = ("user", "project")
        ordering = ["user__username"]


class Issue(models.Model):
    class Priority(models.TextChoices):
        LOW = "LOW", "LOW"
        MEDIUM = "MEDIUM", "MEDIUM"
        HIGH = "HIGH", "HIGH"

    class Tag(models.TextChoices):
        BUG = "BUG", "BUG"
        FEATURE = "FEATURE", "FEATURE"
        TASK = "TASK", "TASK"

    class Status(models.TextChoices):
        TODO = "To Do", "To Do"
        IN_PROGRESS = "In Progress", "In Progress"
        FINISHED = "Finished", "Finished"

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="issues")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="authored_issues")
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_issues",
    )
    title = models.CharField(max_length=128)
    description = models.TextField(blank=True)
    priority = models.CharField(
        max_length=10, choices=Priority.choices, default=Priority.MEDIUM
    )
    tag = models.CharField(max_length=10, choices=Tag.choices, default=Tag.BUG)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.TODO)
    created_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_time"]


class Comment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name="comments")
    author = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="authored_comments"
    )
    description = models.TextField()
    created_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_time"]
