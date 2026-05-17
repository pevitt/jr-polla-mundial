from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from .models import Participant


class ParticipantInline(admin.StackedInline):
    model = Participant
    can_delete = False
    verbose_name_plural = "Participant profile"
    fields = ["telegram_id", "is_active", "total_points"]
    readonly_fields = ["total_points"]


admin.site.unregister(User)


@admin.register(User)
class UserWithParticipantAdmin(UserAdmin):
    inlines = [ParticipantInline]


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ["__str__", "telegram_id", "is_active", "total_points", "updated_at"]
    list_filter = ["is_active"]
    search_fields = ["user__username", "user__first_name", "user__last_name"]
    readonly_fields = ["id", "total_points", "created_at", "updated_at"]
