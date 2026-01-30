from django.urls import path
from .views import (
    ElectionListView, 
    PositionListView, 
    PositionCreateView, 
    PositionDetailView,
    election_watch_api,
    CandidateStatusView,
)
from .views_option4 import (
    positions_api,
    position_candidates_api,
    election_candidates_api,
)

urlpatterns = [
    path("", ElectionListView.as_view(), name="api-elections"),
    path("<int:election_id>/positions/", PositionListView.as_view(), name="api-election-positions"),
    path("<int:election_id>/positions/<int:pk>/", PositionDetailView.as_view(), name="api-election-position-detail"),
    path("list/", election_watch_api, name="api_elections_list"),
    # Option 4 API (UUID-based, portal-ready)
    path("v2/<uuid:election_id>/positions/", positions_api, name="api-v2-positions"),
    path("v2/<uuid:election_id>/positions/<uuid:position_id>/candidates/", position_candidates_api, name="api-v2-position-candidates"),
    path("v2/<uuid:election_id>/candidates/", election_candidates_api, name="api-v2-election-candidates"),
    path("v1/candidates/<uuid:candidate_id>/status/", CandidateStatusView.as_view(), name="api-candidate-status"),
]
