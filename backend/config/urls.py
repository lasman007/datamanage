"""Root URL configuration."""
from django.contrib import admin
from django.urls import path, include
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path("admin/", admin.site.urls),
    # API docs
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    # App APIs
    path("api/auth/", include("apps.accounts.urls")),
    path("api/dimensions/", include("apps.dimensions.urls")),
    path("api/submissions/", include("apps.submissions.urls")),
    path("api/warehouse/", include("apps.warehouse.urls")),
    path("api/analytics/", include("apps.analytics.urls")),
    path("api/audit/", include("apps.audit.urls")),
]
