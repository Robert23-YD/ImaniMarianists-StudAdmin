from django.urls import path
from . import views

# Define the application namespace for clarity in reverse lookups
app_name = 'StudentMonitoring'

urlpatterns = [
    # 1. NEW HOME PAGE ROUTE: Maps the root path to the home dashboard view
    path('', views.home, name='home'),

    # Student Management
    path('students/', views.student_list, name='student_list'),
    path('students/add/', views.add_student, name='add_student'),
    path('students/edit/<str:student_id>/', views.add_student, name='edit_student'),
    path('students/delete/<str:student_id>/', views.delete_student, name='delete_student'),
    
    # 2. General Report: Shows overall progress grouped by course (Moved from the root path)
    path('reports/overview/', views.overall_course_report, name='overall_course_report'),
    
    # Individual Report: Shows detailed, individualized student progress
    path('student/<str:student_id>/', views.individual_student_report, name='individual_student_report'),
    
    # Path for adding new student records via manual entry form
    # path('add/', views.add_student, name='add_student'), # Removed old path in favor of students/add/
    
    # Course Configuration (Creation/Editing):
    # Path for creating a NEW course (no ID)
    path('config/', views.configure_courses, name='configure_courses'),
    
    # Path for editing an existing course by its PK.
    # FIX: Renamed 'edit_course' to 'configure_courses' to resolve the ReverseNotFound error.
    path('config/<int:course_id>/', views.configure_courses, name='configure_courses'),
    
    # AJAX endpoint for fetching subjects based on the selected course in the student form
    path('ajax/get-subjects/', views.get_subjects_ajax, name='get_subjects_ajax'),
]
