from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Comment, Contributor, Issue, Project

User = get_user_model()


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "password",
            "first_name",
            "last_name",
            "age",
            "phone",
            "can_be_contacted",
            "can_data_be_shared",
        )

    def validate_age(self, value):
        if value < 15:
            raise serializers.ValidationError(
                "L'utilisateur doit avoir au moins 15 ans."
            )
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            "id",
            "username",
            "first_name",
            "last_name",
            "age",
            "phone",
            "can_be_contacted",
            "can_data_be_shared",
        )
        read_only_fields = ("id", "username")


class ProjectSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = Project
        fields = (
            "id",
            "title",
            "description",
            "project_type",
            "author",
            "created_time",
        )
        read_only_fields = ("id", "author", "created_time")


class IssueSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = Issue
        fields = (
            "id",
            "title",
            "description",
            "priority",
            "tag",
            "status",
            "assigned_to",
            "author",
            "created_time",
        )
        read_only_fields = ("id", "author", "created_time")

    def validate_assigned_to(self, value):
        if value is None:
            return value
        project = self.context.get("project")
        if project and not project.contributors.filter(pk=value.pk).exists():
            raise serializers.ValidationError(
                "Le contributeur assigné doit appartenir au projet."
            )
        return value


class CommentSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "description", "author", "created_time")
        read_only_fields = ("id", "author", "created_time")


class ContributorCreateSerializer(serializers.Serializer):
    user = serializers.PrimaryKeyRelatedField(queryset=User.objects.all())

    def validate_user(self, value):
        project = self.context["project"]
        if Contributor.objects.filter(project=project, user=value).exists():
            raise serializers.ValidationError(
                "Cet utilisateur est déjà contributeur du projet."
            )
        return value
