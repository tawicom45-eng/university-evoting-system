from django.urls import path
from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.DashboardIndexView.as_view(), name="index"),
    path("", views.DashboardIndexView.as_view(), name="dashboard"),
    path("metrics/", views.metrics_api, name="metrics_api"),
    path("metrics/timeseries/", views.metrics_timeseries, name="metrics_timeseries"),
    path("metrics/prometheus/", views.metrics_prometheus, name="metrics_prometheus"),
    path("metrics/export.csv", views.metrics_export_csv, name="metrics_export_csv"),
    # user dashboards
    path("users/", views.UserListView.as_view(), name="user_list"),
    path("users/me/", views.MyDashboardRedirectView.as_view(), name="my_dashboard"),
    path("users/<str:username>/", views.user_dashboard_view, name="user_dashboard"),
]
