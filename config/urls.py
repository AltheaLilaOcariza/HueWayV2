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
from django.views.generic import TemplateView


urlpatterns = [
    path('admin/', admin.site.urls),
    path("accounts/", include("accounts.urls")),  # /accounts/register/ page
    path("accounts/", include("allauth.urls")),     # login,logout Google/Facebook
  
    path("settings/", include("preferences.urls")),
    path("notification/", TemplateView.as_view(template_name="preferences/notification.html"), name="notification",),
    path("font-size/", TemplateView.as_view(template_name="preferences/font_size.html"), name="font_size",),

    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path('scan/', include('recognition.urls'))
]

