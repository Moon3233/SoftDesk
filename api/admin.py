from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Comment, Contributor, Issue, Project, User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        (
            "SoftDesk",
            {
                "fields": (
                    "age",
                    "phone",
                    "can_be_contacted",
                    "can_data_be_shared",
                )
            },
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "SoftDesk",
            {
                "fields": (
                    "age",
                    "phone",
                    "can_be_contacted",
                    "can_data_be_shared",
                )
            },
        ),
    )


admin.site.register(Project)
admin.site.register(Contributor)
admin.site.register(Issue)
admin.site.register(Comment)
