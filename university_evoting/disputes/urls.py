from django.urls import path
from .views import ComplaintCreateView, AppealFormView

urlpatterns = [
    path("appeal/", AppealFormView.as_view(), name="appeal-form"),
    path("create/", ComplaintCreateView.as_view(), name="api-complaint-create"),
]
