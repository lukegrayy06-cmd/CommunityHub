from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.index, name='index'),
    path('about/', views.about, name='about'),
    path('home/', views.home, name='home'),
    path('add/', views.add_event, name='add_event'),
    path('comment/<int:event_id>/', views.add_comment, name='add_comment'),
    path('like/<int:event_id>/', views.like_event, name='like_event'),
    path('signup/', views.signup, name='signup'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('profile/', views.profile, name='profile'),
    path('delete-event/<int:event_id>/', views.delete_event, name='delete_event'),
    path('contact/', views.contact, name='contact'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('approve-event/<int:event_id>/', views.approve_event, name='approve_event'),
    path('reject-event/<int:event_id>/', views.reject_event, name='reject_event'),
]