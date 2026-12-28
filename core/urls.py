from django.urls import path
from . import views

urlpatterns = [
    path("register/",views.register_view,name='register'),
    path("login/",views.login_view,name='login'),
    path("logout/",views.logout_view,name='logout'),
    path("dashboard/",views.dashboard_view,name='dashboard'),
    path('teams/', views.teams_view, name='teams'),
    path('projects/', views.projects_view, name='projects'),
    path('projects/delete/<int:project_id>/', views.delete_project_view, name='delete_project'),
    path('tasks/', views.tasks_view, name='tasks'),
    path('tasks/edit/<int:task_id>/', views.edit_task_view, name='edit_task'),
    path('tasks/delete/<int:task_id>/',views.delete_task_view,name='delete_task'),
    path('tasks/<int:task_id>/progress/',views.update_task_progress_view,name='update_task_progress'),
]