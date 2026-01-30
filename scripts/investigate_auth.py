import os
from django.conf import settings
from django.contrib.auth import get_user_model, authenticate

out_path = '/app/investigate_auth_results.txt'
with open(out_path, 'w') as out:
    out.write('AUTHENTICATION_BACKENDS:\n')
    try:
        for b in getattr(settings, 'AUTHENTICATION_BACKENDS', []):
            out.write(f' - {b}\n')
    except Exception as e:
        out.write('Unable to read AUTHENTICATION_BACKENDS: %s\n' % e)

    User = get_user_model()
    out.write('\nSAMPLE USERS CHECK (first 6 from admin_credentials_voters.txt)\n')
    creds_path = os.path.join(os.getcwd(), 'admin_credentials_voters.txt')
    if not os.path.exists(creds_path):
        out.write('Missing admin_credentials_voters.txt at %s\n' % creds_path)
    else:
        with open(creds_path) as fh:
            content = fh.read()
        parts = [p.strip() for p in content.split('---') if p.strip()]
        samples = parts[:6]
        for idx, p in enumerate(samples, start=1):
            data = {}
            for line in p.splitlines():
                if ':' in line:
                    k,v = line.split(':',1)
                    data[k.strip()] = v.strip()
            username = data.get('username')
            email = data.get('email')
            password = data.get('password')
            inst = data.get('institution_id')
            out.write(f'\nUser #{idx}: username={username} email={email} inst={inst}\n')
            try:
                u = User.objects.filter(username__iexact=username).first()
                if not u:
                    u = User.objects.filter(email__iexact=email).first()
                out.write(' DB user found: %s\n' % bool(u))
                if u:
                    out.write('  is_active=%s is_staff=%s is_superuser=%s\n' % (u.is_active, getattr(u,'is_staff',False), getattr(u,'is_superuser',False)))
                    # check password using check_password
                    try:
                        ok_check = u.check_password(password)
                        out.write('  check_password(password) => %s\n' % ok_check)
                    except Exception as e:
                        out.write('  check_password error: %s\n' % e)
                    # try authenticate
                    try:
                        auth_user = authenticate(None, username=username, password=password)
                        out.write('  authenticate(username) => %s\n' % (auth_user is not None))
                    except Exception as e:
                        out.write('  authenticate error: %s\n' % e)
                    # institution_id attribute
                    try:
                        inst_attr = getattr(u, 'institution_id', None)
                        out.write('  institution_id field on user: %s\n' % (inst_attr))
                    except Exception as e:
                        out.write('  institution_id access error: %s\n' % e)
                    # profile inspection
                    try:
                        from accounts.models import Profile
                        p = Profile.objects.filter(user=u).first()
                        out.write('  Profile exists: %s\n' % bool(p))
                        if p:
                            # list common attrs
                            attrs = ['role','department','student_id','year_of_study']
                            for a in attrs:
                                out.write('   %s=%s\n' % (a, getattr(p,a, None)))
                            # show all model fields
                            fields = [f.name for f in Profile._meta.get_fields()]
                            out.write('   Profile fields: %s\n' % (fields,))
                    except Exception as e:
                        out.write('  Profile model/access error: %s\n' % e)
                else:
                    out.write('  No matching DB user found for this sample.\n')
            except Exception as e:
                out.write(' Error querying user: %s\n' % e)

    # Check for Department-like model existence
    out.write('\nDEPARTMENT MODEL CHECKS\n')
    dept_candidates = [
        'departments.models','academics.models','accounts.models','profiles.models','core.models'
    ]
    found = False
    for cand in dept_candidates:
        try:
            mod = __import__(cand, fromlist=['Department'])
            if hasattr(mod, 'Department'):
                out.write(f' Found Department in {cand}\n')
                out.write('  Department fields: %s\n' % [f.name for f in mod.Department._meta.get_fields()])
                found = True
                break
        except Exception:
            continue
    if not found:
        out.write(' No Department model found in known locations.\n')

    # Print number of Profile records with department non-null
    try:
        from accounts.models import Profile
        count_with_dept = Profile.objects.exclude(department__isnull=True).exclude(department='').count()
        out.write(f' Profiles with department set: {count_with_dept}\n')
    except Exception as e:
        out.write(' Could not count Profile.department: %s\n' % e)

    out.write('\nDONE\n')

print('WROTE', out_path)
