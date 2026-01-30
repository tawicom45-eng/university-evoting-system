from django.db import migrations, models
import uuid
import django.conf


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name='AIConversation',
            fields=[
                ('id', models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)),
                ('portal', models.CharField(max_length=16, choices=[('students','Students'),('staff','Staff'),('admin','Admin')])),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(null=True, blank=True, on_delete=models.SET_NULL, to=django.conf.settings.AUTH_USER_MODEL)),
            ],
        ),
        migrations.CreateModel(
            name='AIMessage',
            fields=[
                ('id', models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)),
                ('sender', models.CharField(max_length=8, choices=[('user','User'),('ai','AI')])),
                ('message', models.TextField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.CreateModel(
            name='SupportTicket',
            fields=[
                ('id', models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)),
                ('portal', models.CharField(max_length=16, choices=[('students','Students'),('staff','Staff'),('admin','Admin')])),
                ('subject', models.TextField()),
                ('description', models.TextField()),
                ('category', models.CharField(max_length=16, choices=[('login','Login'),('otp','OTP'),('eligibility','Eligibility'),('voting','Voting'),('bug','Bug'),('other','Other')], default='other')),
                ('priority', models.CharField(max_length=8, choices=[('low','Low'),('medium','Medium'),('high','High')], default='medium')),
                ('status', models.CharField(max_length=16, choices=[('open','Open'),('in_progress','In Progress'),('resolved','Resolved')], default='open')),
                ('ai_summary', models.TextField(null=True, blank=True)),
                ('ai_suggested_action', models.TextField(null=True, blank=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('resolved_at', models.DateTimeField(null=True, blank=True)),
                ('admin_note', models.TextField(null=True, blank=True)),
            ],
        ),
        migrations.CreateModel(
            name='SecurityAlert',
            fields=[
                ('id', models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)),
                ('severity', models.CharField(max_length=8, choices=[('low','Low'),('medium','Medium'),('high','High')])),
                ('title', models.TextField()),
                ('description', models.TextField()),
                ('metadata', models.JSONField(default=dict)),
                ('detected_by', models.CharField(max_length=8, choices=[('ai','AI'),('rule','Rule')])),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('resolved_at', models.DateTimeField(null=True, blank=True)),
                ('resolution_note', models.TextField(null=True, blank=True)),
            ],
        ),
        migrations.AddField(
            model_name='aimessage',
            name='conversation',
            field=models.ForeignKey(on_delete=models.deletion.CASCADE, related_name='messages', to='ai_ops.aiconversation'),
        ),
        migrations.AddField(
            model_name='supportticket',
            name='resolved_by',
            field=models.ForeignKey(null=True, blank=True, on_delete=models.deletion.SET_NULL, related_name='resolved_tickets', to=django.conf.settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='supportticket',
            name='user',
            field=models.ForeignKey(on_delete=models.deletion.CASCADE, to=django.conf.settings.AUTH_USER_MODEL),
        ),
        migrations.AddField(
            model_name='securityalert',
            name='resolved_by',
            field=models.ForeignKey(null=True, blank=True, on_delete=models.deletion.SET_NULL, related_name='resolved_alerts', to=django.conf.settings.AUTH_USER_MODEL),
        ),
    ]
