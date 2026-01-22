# aky_finance/urls.py

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('facturation/', include('facturation.urls')),
    path('comptabilite/', include('comptabilite.urls')),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)