from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.defaults import page_not_found, server_error

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("apps.dashboard.urls")),
    path("auth/", include("apps.accounts.urls")),
    path("players/", include("apps.players.urls")),
    path("matches/", include("apps.matches.urls")),
]

handler404 = "badminton_tracker.urls.custom_404"
handler500 = "badminton_tracker.urls.custom_500"


def custom_404(request, exception):
    return page_not_found(request, exception, template_name="404.html")


def custom_500(request):
    return server_error(request, template_name="500.html")


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
