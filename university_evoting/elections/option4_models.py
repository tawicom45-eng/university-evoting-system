import uuid
from django.db import models


class Department(models.Model):
    id = models.UUIDField(primary_key=True)
    code = models.TextField()
    name = models.TextField()
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "departments"


class PortalUser(models.Model):
    id = models.UUIDField(primary_key=True)
    role = models.TextField()
    institution_id = models.TextField(unique=True)
    full_name = models.TextField()
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, db_column="department_id", null=True)
    year_of_study = models.IntegerField(null=True)
    email = models.TextField(null=True)
    phone = models.TextField(null=True)
    password_hash = models.TextField()
    is_active = models.BooleanField(default=True)
    is_locked = models.BooleanField(default=False)
    failed_logins = models.IntegerField(default=0)
    last_login_at = models.DateTimeField(null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "users"


class ElectionV2(models.Model):
    id = models.UUIDField(primary_key=True)
    title = models.TextField()
    description = models.TextField(null=True)
    status = models.TextField()
    start_at = models.DateTimeField(null=True)
    end_at = models.DateTimeField(null=True)
    created_by = models.UUIDField(null=True)
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "elections"


class PositionV2(models.Model):
    id = models.UUIDField(primary_key=True)
    election = models.ForeignKey(ElectionV2, on_delete=models.CASCADE, db_column="election_id")
    name = models.TextField()
    description = models.TextField(null=True)
    display_order = models.IntegerField(default=1)
    max_winners = models.IntegerField(default=1)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = "positions"
        ordering = ["display_order", "name"]


class CandidateV2(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    election = models.ForeignKey(ElectionV2, on_delete=models.CASCADE, db_column="election_id")
    position = models.ForeignKey(PositionV2, on_delete=models.CASCADE, db_column="position_id")
    user = models.ForeignKey(PortalUser, on_delete=models.CASCADE, db_column="user_id")
    qr_slug = models.UUIDField(db_column="qr_slug", null=True)
    status = models.TextField()
    manifesto = models.TextField(null=True)
    photo_url = models.TextField(null=True)
    submitted_at = models.DateTimeField()
    reviewed_by = models.UUIDField(null=True)
    reviewed_at = models.DateTimeField(null=True)
    reason = models.TextField(null=True)

    class Meta:
        managed = False
        db_table = "candidates"
        ordering = ["position__display_order", "submitted_at"]
