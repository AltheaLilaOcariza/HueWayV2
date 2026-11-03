from django.urls import path
from . import views

urlpatterns = [
    path('', views.scan_view, name='scan'),
    path('color/', views.scan_color, name='scan_color'), # request to scan color from image
    path('history/', views.scan_history, name='scan_history'),       # history page
    path('<int:pk>/delete/', views.scan_delete, name='scan_delete') # delete one scan
]