from django.urls import path
from . import views
from contact.views import AdminContactListAPI, AdminContactDetailAPI

urlpatterns = [
    path('profile/', views.profile_api),
    path('projects/', views.ProjectListAPI.as_view()),
    path('projects/<slug:slug>/', views.ProjectDetailAPI.as_view()),
    path('skills/', views.SkillListAPI.as_view()),
    path('education/', views.EducationListAPI.as_view()),
    path('experience/', views.ExperienceListAPI.as_view()),
    path('achievements/', views.AchievementListAPI.as_view()),
    path('csrf/', views.csrf_api),
    path('auth/login/', views.login_api),
    path('auth/logout/', views.logout_api),
    path('auth/me/', views.me_api),
    path('auth/change-password/', views.change_password_api),
    path('admin/dashboard/', views.dashboard_api),
    path('admin/projects/', views.AdminProjectListAPI.as_view()),
    path('admin/projects/<int:pk>/', views.AdminProjectDetailAPI.as_view()),
    path('admin/skills/', views.AdminSkillListAPI.as_view()),
    path('admin/skills/<int:pk>/', views.AdminSkillDetailAPI.as_view()),
    path('admin/education/', views.AdminEducationListAPI.as_view()),
    path('admin/education/<int:pk>/', views.AdminEducationDetailAPI.as_view()),
    path('admin/experience/', views.AdminExperienceListAPI.as_view()),
    path('admin/experience/<int:pk>/', views.AdminExperienceDetailAPI.as_view()),
    path('admin/achievements/', views.AdminAchievementListAPI.as_view()),
    path('admin/achievements/<int:pk>/', views.AdminAchievementDetailAPI.as_view()),
    path('admin/profile/', views.AdminProfileAPI.as_view()),
    path('admin/messages/', AdminContactListAPI.as_view()),
    path('admin/messages/<int:pk>/', AdminContactDetailAPI.as_view()),
]
