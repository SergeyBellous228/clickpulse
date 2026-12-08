from django.db import models
from django.db.models.functions import Now


class ShortLink(models.Model):

    slug = models.SlugField(max_length=50, unique=True, verbose_name="name")
    base_url = models.URLField(max_length=500, verbose_name="base URL")
    utm_params = models.JSONField(default=dict, blank=True, verbose_name="UTM params")
    brand_color = models.CharField(max_length=7, default="#000000", verbose_name="brand color")
    max_clicks = models.PositiveIntegerField(null=True, blank=True, verbose_name="max limit of clicks")
    clicks_count = models.PositiveIntegerField(default=0, db_default=0, verbose_name="clicks count")

    cost_per_click = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="cost of click")
    spent_budget = models.GeneratedField(
        expression=models.F("clicks_count") * models.F("cost_per_click"),
        output_field=models.DecimalField(max_digits=12, decimal_places=2),
        db_persist=True,
        verbose_name="spent budget"
    )

    class Meta:
        verbose_name = "link shortener"
        verbose_name_plural = "link shorteners"

    def __str__(self):
        return f"{self.slug} -> {self.base_url}"

class ClickLog(models.Model):

    link = models.ForeignKey(
        ShortLink,
        on_delete=models.CASCADE,
        related_name="clicks",
        verbose_name="Short link"
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name="IP address")
    user_agent = models.TextField(blank=True, verbose_name='User-Agent')
    referer = models.CharField(max_length=500, null=True, blank=True, verbose_name="Referer")
    created_at = models.DateTimeField(db_default=Now(), verbose_name="time of creation")

    class Meta:
        verbose_name = "log of click"
        verbose_name_plural = "log of clicks"
        ordering = ['-created_at']
