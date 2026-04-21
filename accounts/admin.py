from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'
    fields = ['role', 'avatar', 'bio', 'xp_points', 'streak_days', 'github_url', 'linkedin_url']


class UserAdmin(BaseUserAdmin):
    inlines = [UserProfileInline]
    list_display = ['username', 'email', 'first_name', 'last_name', 'get_role', 'get_xp']

    def get_role(self, obj):
        try:
            return obj.profile.role
        except Exception:
            return '-'
    get_role.short_description = 'Role'

    def get_xp(self, obj):
        try:
            return obj.profile.xp_points
        except Exception:
            return 0
    get_xp.short_description = 'XP'


admin.site.unregister(User)
admin.site.register(User, UserAdmin)
