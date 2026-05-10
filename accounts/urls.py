from django.urls import path
from .views import login_view, logout_view, register_view, profile_view, social_mock_login

urlpatterns = [
    path('login/', login_view, name='login'),
    path('social-login/', social_mock_login, name='social_mock_login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    path('profile/', profile_view, name='profile'),
]
