# core/urls.py 

from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Student Dashboards
    path('dashboard/', views.student_dashboard, name='student_dashboard'),
    path('news/', views.news_list, name='news_list'),
    path('news/<int:pk>/', views.news_detail_view, name='news_detail'),
    path('scores/', views.my_scores, name='my_scores'),
    path('attendance/', views.my_attendance, name='my_attendance'),
    
    # Teacher Panel
    path('teacher-panel/', views.teacher_panel, name='teacher_panel'),
    # ✅ مسیرهای جدید برای استاد
    path('teacher-panel/attendance/<int:student_id>/', views.take_attendance, name='take_attendance'),
    path('teacher-panel/award-coins/<int:student_id>/', views.award_coins, name='award_coins'),

    # News Manager Panel
    path('news-manager/panel/', views.news_manager_panel, name='news_manager_panel'),
    path('news-manager/create/', views.news_create_view, name='news_create'),
    path('news-manager/edit/<int:pk>/', views.news_edit_view, name='news_edit'),
    path('news-manager/settings/', views.sitesetting_edit_view, name='sitesetting_edit'),
]