from django import forms
from django.db.models import Q
from django.http import HttpResponseGone
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import ShortLinkForm
from .models import ShortLink
from .services import LinkExhaustedError, create_short_link, record_link_click

class LinkSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        label="Пошук",
        widget=forms.SearchInput(attrs={"placeholder": "Пошук за slug або URL..."}),
    )


def redirect_link(request, code):
    short_link = get_object_or_404(ShortLink, slug=code)
    try:
        _, target_url = record_link_click(short_link, request)
    except LinkExhaustedError:
        return HttpResponseGone("Термін дії посилання вичерпано (досягнуто ліміт кліків).")

    return redirect(target_url)


def link_list(request):
    form = LinkSearchForm(request.GET)
    links = ShortLink.objects.all().order_by("-id")

    if form.is_valid():
        query = form.cleaned_data.get("q")
        if query:
            links = links.filter(
                Q(slug__icontains=query) | Q(base_url__icontains=query)
            )

    return render(request, "links/link_list.html", {"links": links, "search_form": form})


def link_create(request):
    if request.method == "POST":
        form = ShortLinkForm(request.POST)
        if form.is_valid():
            create_short_link(form.cleaned_data)
            return redirect("links:list")
    else:
        form = ShortLinkForm()

    return render(
        request,
        "links/link_form.html",
        {"form": form, "title": "Створити коротке посилання"},
    )


def link_edit(request, pk):
    short_link = get_object_or_404(ShortLink, pk=pk)

    if request.method == "POST":
        form = ShortLinkForm(request.POST, instance=short_link)
        if form.is_valid():
            link = form.save(commit=False)
            utm_params = {}
            for key in ("utm_source", "utm_medium", "utm_campaign"):
                val = form.cleaned_data.get(key)
                if val:
                    utm_params[key] = val
            link.utm_params = utm_params
            link.save()
            return redirect("links:list")
    else:
        initial_utm = {
            "utm_source": short_link.utm_params.get("utm_source", ""),
            "utm_medium": short_link.utm_params.get("utm_medium", ""),
            "utm_campaign": short_link.utm_params.get("utm_campaign", ""),
        }
        form = ShortLinkForm(instance=short_link, initial=initial_utm)

    return render(
        request,
        "links/link_form.html",
        {"form": form, "title": f"Редагувати: {short_link.slug}"},
    )


@require_POST
def link_delete(request, pk):
    short_link = get_object_or_404(ShortLink, pk=pk)
    short_link.delete()
    return redirect("links:list")
