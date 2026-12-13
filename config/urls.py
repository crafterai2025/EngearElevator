from django.contrib import admin
from django.urls import path
from yenas import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),

    path('asansorler/', views.elevator_list, name='elevator_list'),
    path('asansorler/yeni/', views.elevator_create, name='elevator_create'),
    path('asansorler/<int:pk>/', views.elevator_detail, name='elevator_detail'),
    path('asansorler/<int:pk>/duzenle/', views.elevator_update, name='elevator_update'),
    path('asansorler/<int:pk>/sil/', views.elevator_delete, name='elevator_delete'),

    path('arizalar/', views.fault_list, name='fault_list'),
    path('arizalar/yeni/', views.fault_create, name='fault_create'),
    path('arizalar/<int:pk>/duzenle/', views.fault_update, name='fault_update'),
    path('arizalar/ai-oneri/', views.fault_ai_suggest, name='fault_ai_suggest'),

    path('bakimlar/', views.maintenance_list, name='maintenance_list'),
    path('bakimlar/yeni/', views.maintenance_create, name='maintenance_create'),
    path('bakimlar/<int:pk>/duzenle/', views.maintenance_update, name='maintenance_update'),

    path('arizalar/<int:pk>/sil/', views.fault_delete, name='fault_delete'),
    path('bakimlar/<int:pk>/sil/', views.maintenance_delete, name='maintenance_delete'),

    path('giris/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('cikis/', auth_views.LogoutView.as_view(), name='logout'),
]