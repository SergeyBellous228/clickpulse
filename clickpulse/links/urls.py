from django.urls import path
from . import views

app_name = 'links'

urlpatterns = [
    path('s/<slug:code>/', views.redirect_link, name='redirect'),
    path('', views.link_list, name='list'),
    path('create/', views.link_create, name='create'),
    path('<int:pk>/edit/', views.link_edit, name='edit'),
    path('<int:pk>/delete/', views.link_delete, name='delete'),
]
