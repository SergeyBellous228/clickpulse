from django.contrib import admin
from .models import ShortLink, ClickLog


@admin.register(ShortLink)
class ShortLinkAdmin(admin.ModelAdmin):
    list_display = ("slug", "base_url", "clicks_count", "max_clicks", "cost_per_click", "spent_budget")
    search_fields = ("slug", "base_url")
    readonly_fields = ("clicks_count", "spent_budget")


@admin.register(ClickLog)
class ClickLogAdmin(admin.ModelAdmin):
    list_display = ("link", "ip_address", "created_at")
    list_filter = ("link", "created_at")
    search_fields = ("ip_address", "user_agent", "referer")
    readonly_fields = ("link", "ip_address", "user_agent", "referer", "created_at")
