from django.apps import apps
from django.utils import timezone
from datetime import timedelta

now = timezone.now()

Election = apps.get_model('elections', 'Election')
Position = apps.get_model('elections', 'Position')
Candidate = apps.get_model('elections', 'Candidate')

print('Using models:', Election, Position, Candidate)

# Define election specs (name, start_time, end_time, status)
specs = [
    ('Active Election', now - timedelta(days=1), now + timedelta(days=7), 'active'),
    ('Complete Election', now - timedelta(days=30), now - timedelta(days=1), 'completed'),
    ('Upcoming Election', now + timedelta(days=7), now + timedelta(days=14), 'upcoming'),
]

created = []
for name, start, end, status in specs:
    data = {
        'name': name,
        'description': f'Description for {name}',
        'category': 'general',
        'status': status,
        'start_time': start,
        'end_time': end,
        'is_published': True if status in ('active','completed') else False,
    }
    try:
        e = Election.objects.create(**data)
        created.append(e)
        print('Created election:', e.id, e.name)
    except Exception as ex:
        print('Failed creating election', name, ex)

position_names = ['President', 'Secretary']
candidate_names = ['Alice Anderson', 'Bob Brown']

for e in created:
    for pos_name in position_names:
        try:
            p = Position.objects.create(election=e, name=pos_name)
            print('  Created position:', p.id, p.name)
        except Exception as ex:
            print('  Failed creating position', pos_name, ex)
            continue

        for cname in candidate_names:
            try:
                c = Candidate.objects.create(position=p, name=cname, approved=True)
                print('    Created candidate:', c.id, c.name)
            except Exception as ex:
                print('    Failed creating candidate', cname, ex)

print('\nSummary counts:')
print('Elections:', Election.objects.count())
print('Positions:', Position.objects.count())
print('Candidates:', Candidate.objects.count())
