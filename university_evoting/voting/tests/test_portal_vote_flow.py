from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from django.db import connection
from elections.models import Election, Position, Candidate
from voting.models import VoteToken, EncryptedVote
import uuid


class PortalVoteFlowTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="student1", password="pass12345")
        now = timezone.now()
        self.election = Election.objects.create(
            name="Test Election",
            description="",
            start_time=now - timezone.timedelta(hours=1),
            end_time=now + timezone.timedelta(hours=1),
            is_published=True,
        )
        self.position = Position.objects.create(election=self.election, name="Chairperson")
        self.candidate = Candidate.objects.create(position=self.position, name="Alice", approved=True)

        # add eligibility row directly
        with connection.cursor() as cur:
            cur.execute(
                "INSERT INTO election_eligible_voters (id, election_id, user_id, added_at) VALUES (%s, %s, %s, NOW()) ON CONFLICT DO NOTHING",
                [uuid.uuid4(), self.election.id, self.user.id],
            )

    def test_student_can_cast_when_eligible(self):
        self.client.login(username="student1", password="pass12345")
        # issue token
        token = VoteToken.objects.create(user=self.user, election=self.election)
        res = self.client.post(
            reverse("api-cast-vote"),
            {
                "token": str(token.token),
                "position_id": self.position.id,
                "candidate_id": self.candidate.id,
            },
        )
        self.assertEqual(res.status_code, 201, res.content)
        self.assertTrue(EncryptedVote.objects.filter(candidate=self.candidate).exists())

    def test_student_blocked_when_not_eligible(self):
        # remove eligibility
        with connection.cursor() as cur:
            cur.execute("DELETE FROM election_eligible_voters WHERE user_id=%s", [self.user.id])
        self.client.login(username="student1", password="pass12345")
        token = VoteToken.objects.create(user=self.user, election=self.election)
        res = self.client.post(
            reverse("api-cast-vote"),
            {
                "token": str(token.token),
                "position_id": self.position.id,
                "candidate_id": self.candidate.id,
            },
        )
        self.assertEqual(res.status_code, 403)
