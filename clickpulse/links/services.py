from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse
from django.db import transaction
from django.db.models import F
from .models import ClickLog, ShortLink


class LinkExhaustedError(Exception):
    pass


def build_target_url(base_url: str, utm_params: dict) -> str:
    if not utm_params:
        return base_url

    parsed = urlparse(base_url)
    query_params = dict(parse_qsl(parsed.query))
    query_params.update(utm_params)

    new_query = urlencode(query_params)
    return urlunparse(parsed._replace(query=new_query))


def extract_click_metadata(request) -> dict:
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip_address = x_forwarded_for.split(",")[0].strip()
    else:
        ip_address = request.META.get("REMOTE_ADDR")

    return {
        "ip_address": ip_address,
        "user_agent": request.META.get("HTTP_USER_AGENT", ""),
        "referer": request.META.get("HTTP_REFERER") or "",
    }


def create_short_link(cleaned_data: dict) -> ShortLink:
    utm_params = {}
    for key in ("utm_source", "utm_medium", "utm_campaign"):
        val = cleaned_data.get(key)
        if val:
            utm_params[key] = val

    return ShortLink.objects.create(
        slug=cleaned_data["slug"],
        base_url=cleaned_data["base_url"],
        utm_params=utm_params,
        brand_color=cleaned_data.get("brand_color", "#000000"),
        max_clicks=cleaned_data.get("max_clicks"),
        cost_per_click=cleaned_data.get("cost_per_click", 0),
    )


def record_link_click(short_link: ShortLink, request) -> tuple[ClickLog, str]:
    if short_link.max_clicks is not None and short_link.clicks_count >= short_link.max_clicks:
        raise LinkExhaustedError("Ліміт кліків вичерпано.")

    meta = extract_click_metadata(request)

    with transaction.atomic():
        log = ClickLog.objects.create(
            link=short_link,
            ip_address=meta["ip_address"],
            user_agent=meta["user_agent"],
            referer=meta["referer"],
        )
        ShortLink.objects.filter(pk=short_link.pk).update(
            clicks_count=F("clicks_count") + 1
        )

    target_url = build_target_url(short_link.base_url, short_link.utm_params)
    return log, target_url
