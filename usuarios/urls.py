

from django.urls import path
from . import views

app_name = 'usuarios'

urlpatterns = [
    # Páginas públicas
    path('', views.home, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    
    # Páginas autenticadas
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('logout/', views.logout_view, name='logout'),
    
    # Páginas administrativas (apenas para super usuários)
    path('painel-admin/', views.admin_dashboard, name='admin_dashboard'),
    path('painel-admin/usuarios/', views.admin_user_list, name='admin_user_list'),
    path('painel-admin/usuarios/<int:user_id>/', views.admin_user_detail, name='admin_user_detail'),
    path('painel-admin/usuarios/<int:user_id>/permissoes/', views.admin_user_permissions, name='admin_user_permissions'),
    path('painel-admin/usuarios/<int:user_id>/excluir/', views.admin_user_delete, name='admin_user_delete'),
    path('painel-admin/logs/', views.admin_logs, name='admin_logs'),
]
