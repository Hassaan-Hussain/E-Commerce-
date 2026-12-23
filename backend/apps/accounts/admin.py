from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import BaseUserCreationForm, UserChangeForm
from .models import User


# 1. Form used on the "Add User" page (/admin/users/user/add/)
class CustomUserCreationForm(BaseUserCreationForm):
    class Meta:
        model = User  # Overrides hardcoded `auth.User`
        fields = ("email",)  # Replaces ("username",)


# 2. Form used on the "Edit User" page (/admin/users/user/<id>/change/)
class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User  # Inherits ReadOnlyPasswordHashField automatically!
        fields = "__all__"


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm

    # Overrides default `('username',)` ordering & search so the list page loads
    ordering = ("email",)
    list_display = ("email", "first_name", "last_name", "is_staff", "is_active")
    list_filter = ("is_staff", "is_superuser", "is_active", "groups")
    search_fields = ("email", "first_name", "last_name")
    filter_horizontal = (
        'groups', 
        'user_permissions',
    )
    # Layout for the "Edit User" page (replaces every mention of 'username' with 'email')
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                ),
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )

    # Layout for the "Add User" page (password1 & password2 come from BaseUserCreationForm)
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "first_name", "last_name", "password1", "password2", "is_staff", "is_active"),
            },
        ),
    )
