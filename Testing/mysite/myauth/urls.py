from django.urls import path
from .views import about_me_view, users_list_view, user_detail_view, user_profile_update_view

app_name = 'myauth'

urlpatterns = [
    path('about-me/', about_me_view, name='about-me'),
    path('users/', users_list_view, name='users-list'),
    path('users/<int:pk>/', user_detail_view, name='user-detail'),
    path('users/<int:pk>/update/', user_profile_update_view, name='user-update'),
]
