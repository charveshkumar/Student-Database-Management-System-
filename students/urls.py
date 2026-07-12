from django.urls import path
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("students/", views.student_list, name="student_list"),
    path("students/add/", views.student_create, name="student_create"),
    path("students/<int:student_id>/", views.student_detail, name="student_detail"),
    path("students/<int:student_id>/edit/", views.student_update, name="student_update"),
    path("students/<int:student_id>/delete/", views.student_delete, name="student_delete"),
    path("enrollments/", views.enrollment_list, name="enrollment_list"),
    path("enrollment/add/<int:student_id>/", views.enrollment_create, name="enrollment_create"),
    path("enrollment/<int:enrollment_id>/edit/", views.enrollment_update, name="enrollment_update"),
    path("enrollment/<int:enrollment_id>/delete/", views.enrollment_delete, name="enrollment_delete"),
    path("courses/", views.course_list, name="course_list"),
    path("courses/student/<int:student_id>/", views.course_detail, name="course_detail"),
    path("assignments/", views.assignment_list, name="assignment_list"),
    path("assignments/<int:enrollment_id>/update/", views.assignment_update, name="assignment_update"),
    path("reports/", views.report_list, name="report_list"),
    path("settings/", views.settings, name="settings"),
    path("settings/export/students/", views.export_students_csv, name="export_students_csv"),
    path("logout/", views.logout_view, name="logout"),
    # path("courses/", views.course_list, name="course_list"),
    # path("courses/add/", views.course_create, name="course_create"),
]
