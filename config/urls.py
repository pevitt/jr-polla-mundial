from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Mundial 2026"
admin.site.site_title = "Mundial 2026"
admin.site.index_title = "Administración"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/tournament/", include("apps.tournament.urls")),
    path("api/participants/", include("apps.participants.urls.api")),
    path("api/predictions/", include("apps.predictions.urls.api")),
    path("bot/", include("apps.bot.urls")),
]
