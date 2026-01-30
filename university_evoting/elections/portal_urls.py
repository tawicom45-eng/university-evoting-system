from django.urls import path
from .views_option4 import student_ballot, staff_ballot, admin_candidates_page

urlpatterns = [
    path("students/<uuid:election_id>/ballot/", student_ballot, name="student-ballot"),
    path("staff/<uuid:election_id>/ballot/", staff_ballot, name="staff-ballot"),
    path("admin/<uuid:election_id>/candidates/", admin_candidates_page, name="admin-candidates-page"),
]
