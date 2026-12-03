"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path 
from django.views.generic import RedirectView, TemplateView
from django.contrib.auth import views as auth_views
from accounts.views import scan_history_view
from django.conf import settings
from django.conf.urls.static import static


urlpatterns = [
    path('admin/', admin.site.urls),

    # Built-in Django internationalization URL for language switching
    path('i18n/', include('django.conf.urls.i18n')),

    path("accounts/", include("accounts.urls")),  # /accounts/register/ page
    path("accounts/", include("allauth.urls")),     # login,logout Google/Facebook
  
    path("settings/", include("preferences.urls")),
    path("notification/", TemplateView.as_view(template_name="preferences/notification.html"), name="notification",),
    path("themes/", TemplateView.as_view(template_name="preferences/themes.html"), name="themes"),
    path("", RedirectView.as_view(url="/accounts/login"), name="home"),
    path('scan/', include('recognition.urls')),

    path('scan/history/', scan_history_view, name='scan_history'),
    
    path(
    "privacy-policy/",
    TemplateView.as_view(template_name="legal/privacy_policy.html"),
    name="privacy_policy",
    ),
    path(
        "terms-of-service/",
        TemplateView.as_view(template_name="legal/terms_of_service.html"),
        name="terms_of_service",
    ),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
