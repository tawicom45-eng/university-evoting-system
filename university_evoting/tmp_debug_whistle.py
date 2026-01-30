from django.test import Client
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
import django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE','evoting_system.settings')
django.setup()
User = get_user_model()
user = User.objects.create_user(username='wb2', email='wb2@example.com', password='password')
from accounts.models import Profile
Profile.objects.create(user=user, role='whistleblower')
client = Client()
client.login(username='wb2', password='password')
url = '/api/accounts/whistleblower-reports/'
small_txt = SimpleUploadedFile('a.txt', b'hello', content_type='text/plain')
large = SimpleUploadedFile('big.mp4', b'a' * (11 * 1024 * 1024), content_type='video/mp4')
bad_type = SimpleUploadedFile('malicious.exe', b'data', content_type='application/x-msdownload')
resp = client.post(url, {'title':'Test','description':'desc'}, files={'files':[small_txt, large, bad_type]})
print('status', resp.status_code)
print(resp.content)
