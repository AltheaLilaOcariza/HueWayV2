from django.urls import path
from . import views

urlpatterns = [
    path('', views.scan_view, name='scan'),
    path('color/', views.scan_color, name='scan_color') # request to scan color from image
]