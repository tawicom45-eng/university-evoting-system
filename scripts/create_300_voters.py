"""Create 300 synthetic Kenyan student users for local/dev environment.

Usage:
    docker compose -f docker-compose.staging.yml exec -T web python manage.py shell < scripts/create_300_voters.py

The script is careful: it will skip existing usernames and emails to avoid duplicates.
It attempts to populate common fields: username, email, password, institution_id, profile.student_id, profile.role='student', profile.department, profile.year_of_study.
"""
from django.contrib.auth import get_user_model
from django.db import transaction
import random
import itertools
import sys

User = get_user_model()

first_names = [
    'James','John','Mary','Grace','Wanjiru','Mwangi','Aisha','Peter','Paul','Faith',
    'Mercy','Esther','Kevin','Michael','Brian','David','Lucy','Wambui','Njeri','Kiptoo',
    'Chelangat','Boniface','Anne','Ruth','Ibrahim','Simon','Peter','Benard','Jose','Daniel'
]
last_names = [
    'Mwangi','Odinga','Kiprono','Mbugua','Kiplagat','Kariuki','Kimani','Njoroge','Omondi','Wanjohi',
    'Ouma','Achieng','Otieno','Onyango','Mutiso','Kiptanui','Cheruiyot','Langat','Koech','Nyongesa'
]

departments = ['Computer Science','Electrical Engineering','Business','Law','Medicine','Economics','Education','Agriculture']

years = ['1','2','3','4']

# Helper to generate a Kenyan-style institution id: e.g. U2025/12345 or STU/2025/001

def gen_institution_id(idx):
    # produce variety: STUD-<year>-<5digits> or U<year>/<5digits>
    year = random.choice(['2023','2024','2025'])
    if random.random() < 0.5:
        return f'U{year}/{10000 + (idx % 90000)}'
    else:
        return f'STU/{year}/{1 + idx:04d}'


def gen_email(first,last,idx):
    local = f"{first}.{last}{idx}".lower()
    domain = random.choice(['student.university.ac.ke','uni.ac.ke','students.university.ke'])
    return f"{local}@{domain}"


def gen_username(first,last,idx):
    # ensure short username
    u = f"{first[0].lower()}{last.lower()}{idx}"
    return u


def gen_password():
    # reasonable dev password pattern
    return ''.join(random.choice('ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789') for _ in range(12))


NUM = 300

created = []

with transaction.atomic():
    for i in range(1, NUM+1):
        first = random.choice(first_names)
        last = random.choice(last_names)
        username = gen_username(first,last,i)
        email = gen_email(first,last,i)
        inst_id = gen_institution_id(i)
        password = gen_password()
        dept = random.choice(departments)
        year = random.choice(years)

        # avoid duplicates
        if User.objects.filter(username__iexact=username).exists() or User.objects.filter(email__iexact=email).exists():
            # try a fallback username
            username = f"{username}{random.randint(10,99)}"
            if User.objects.filter(username__iexact=username).exists():
                continue

        try:
            u = User.objects.create(username=username, email=email, is_active=True)
            u.set_password(password)
            # try common fields
            try:
                setattr(u, 'institution_id', inst_id)
            except Exception:
                pass
            try:
                # set first/last if available
                u.first_name = first
                u.last_name = last
            except Exception:
                pass
            u.save()

            # attempt to create or update profile
            try:
                from accounts.models import Profile
                prof, created_prof = Profile.objects.get_or_create(user=u)
                try:
                    prof.student_id = inst_id
                except Exception:
                    pass
                try:
                    prof.role = 'student'
                except Exception:
                    pass
                try:
                    prof.department = dept
                except Exception:
                    pass
                try:
                    prof.year_of_study = year
                except Exception:
                    pass
                prof.save()
            except Exception:
                pass

            created.append({'username': username, 'email': email, 'password': password, 'institution_id': inst_id, 'first_name': first, 'last_name': last, 'department': dept, 'year': year})
        except Exception as exc:
            print('failed to create', username, exc, file=sys.stderr)

# Print summary and sample
print('CREATED_COUNT', len(created))
for ent in created[:10]:
    print(ent)

# Append all credentials to a file in project root for operator use
try:
    import os
    out_path = os.path.join(os.getcwd(), 'admin_credentials_voters.txt')
    with open(out_path, 'a') as fh:
        fh.write('\n\n# Synthetic voter accounts created by scripts/create_300_voters.py\n')
        for ent in created:
            fh.write(f"username: {ent['username']}\nemail: {ent['email']}\npassword: {ent['password']}\ninstitution_id: {ent['institution_id']}\nfirst_name: {ent['first_name']}\nlast_name: {ent['last_name']}\ndepartment: {ent['department']}\nyear_of_study: {ent['year']}\n---\n")
    print('WROTE', out_path)
except Exception as e:
    print('FAILED WRITE', e)
