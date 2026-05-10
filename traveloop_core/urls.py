from django.contrib import admin
from django.urls import path, include
from travel_app.views import home_view, dashboard_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('auth/', include('accounts.urls')),
    path('travel/', include('travel_app.urls')),
]
