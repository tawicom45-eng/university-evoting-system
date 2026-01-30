from rest_framework import generics, permissions
from rest_framework.views import APIView
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from django.db.models import Count
from .models import Election, Position
from .serializers import ElectionSerializer, PositionSerializer
from voting.models import VoteToken, EncryptedVote
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator


class ElectionListView(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    queryset = Election.objects.filter(is_published=True)
    serializer_class = ElectionSerializer


class PositionListView(generics.ListCreateAPIView):
    serializer_class = PositionSerializer

    class PositionListPermission(permissions.BasePermission):
        def has_permission(self, request, view):
            # allow any authenticated user to list
            if request.method in permissions.SAFE_METHODS:
                return request.user and request.user.is_authenticated
            # allow POST only for admins
            return IsAdminProfile().has_permission(request, view)

    permission_classes = (PositionListPermission,)

    def get_queryset(self):
        election_id = self.kwargs.get("election_id")
        return Position.objects.filter(election_id=election_id)

    def perform_create(self, serializer):
        election_id = self.kwargs.get("election_id")
        election = generics.get_object_or_404(Election, id=election_id)
        serializer.save(election=election)



class IsAdminProfile(permissions.BasePermission):
    """Allow access only to users whose Profile.role == 'admin' or Django is_staff."""

    def has_permission(self, request, view):
        if request.user and request.user.is_authenticated:
            if getattr(request.user, "is_staff", False):
                return True
            profile = getattr(request.user, "profile", None)
            return bool(profile and profile.role == "admin")
        return False


class PositionCreateView(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated, IsAdminProfile)
    serializer_class = PositionSerializer

    def perform_create(self, serializer):
        election_id = self.kwargs.get("election_id")
        election = generics.get_object_or_404(Election, id=election_id)
        serializer.save(election=election)


class PositionDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = (permissions.IsAuthenticated, IsAdminProfile)
    serializer_class = PositionSerializer
    queryset = Position.objects.all()


class CandidateStatusView(APIView):
    """
    Admin-only: approve/reject/withdraw a candidate.
    Body: {"status": "approved"|"rejected"|"withdrawn", "reason": "..."}
    """
    permission_classes = (permissions.IsAuthenticated, IsAdminProfile)

    def post(self, request, candidate_id):
        status_val = request.data.get("status")
        reason = request.data.get("reason", "")
        if status_val not in ("approved", "rejected", "withdrawn"):
            return Response({"detail": "Invalid status"}, status=status.HTTP_400_BAD_REQUEST)
        from .models import Candidate
        candidate = generics.get_object_or_404(Candidate, id=candidate_id)
        candidate.approved = status_val == "approved"
        candidate.save(update_fields=["approved"])
        # audit log hook could be added here
        return Response({"id": candidate.id, "status": status_val, "reason": reason})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def election_watch_api(request):
    """
    Real-time election watch API endpoint.
    Returns all elections with live statistics and user-specific voting status.
    
    Response fields:
    - id: Election ID
    - title: Election name
    - status: active, upcoming, or completed
    - description: Election description
    - start_date: ISO format date
    - end_date: ISO format date
    - candidates_count: Total candidates across all positions
    - votes_cast: Total votes cast in this election
    - participation_rate: Percentage of eligible voters who voted (0-100)
    - voters_count: Total eligible voters
    - has_voted: Whether current user has voted
    """
    try:
        now = timezone.now()
        elections_list = []
        
        # Get all elections
        elections = Election.objects.all().prefetch_related(
            'positions__candidates'
        ).annotate(
            vote_count=Count('encryptedvote', distinct=True),
            token_count=Count('votetoken', distinct=True)
        )
        
        for election in elections:
            # Determine status based on current time
            if election.start_time <= now <= election.end_time:
                status = 'active'
            elif election.start_time > now:
                status = 'upcoming'
            else:
                status = 'completed'
            
            # Count candidates across all positions
            candidates_count = sum(
                position.candidates.filter(approved=True).count() 
                for position in election.positions.all()
            )
            
            # Count votes cast
            votes_cast = EncryptedVote.objects.filter(election=election).count()
            
            # Count eligible voters (VoteTokens issued)
            voters_count = VoteToken.objects.filter(election=election).count()
            
            # Calculate participation rate
            participation_rate = 0
            if voters_count > 0:
                participation_rate = round((votes_cast / voters_count) * 100)
            
            # Check if current user has voted in this election
            has_voted = VoteToken.objects.filter(
                election=election,
                user=request.user,
                used=True
            ).exists()
            
            elections_list.append({
                'id': election.id,
                'title': election.name,
                'status': status,
                'description': election.description or '',
                'start_date': election.start_time.strftime('%Y-%m-%d'),
                'end_date': election.end_time.strftime('%Y-%m-%d'),
                'candidates_count': candidates_count,
                'votes_cast': votes_cast,
                'participation_rate': participation_rate,
                'voters_count': voters_count,
                'has_voted': has_voted,
            })
        
        return Response(elections_list)
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f'Error in election_watch_api: {str(e)}')
        return Response(
            {'error': f'Failed to fetch election data: {str(e)}'}, 
            status=500
        )
