from django.test import Client
import json
c=Client()
users=[('superuser','SuperPass!23','SUPER001'),('admin','AdminPass123!','ADMIN001'),('staff','StaffPass123!','STAFF001'),('student','StudentPass123!','STUDENT001')]
for u,p,i in users:
    for ident in [u, u+'@example.com', i]:
        resp=c.post('/api/login/', data=json.dumps({'identifier':ident,'password':p}), content_type='application/json')
        print(u, 'via', ident, 'status', resp.status_code, resp.content)
