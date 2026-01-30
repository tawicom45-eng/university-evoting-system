from django.apps import apps

found = False
for name in ('Election','Position','Candidate'):
    models = [m for m in apps.get_models() if m.__name__ == name]
    if models:
        for m in models:
            qs = m.objects.all()
            print('\n=== %s.%s (count=%s) ===' % (m._meta.app_label, m.__name__, qs.count()))
            for o in qs:
                if hasattr(o, 'title'):
                    label = getattr(o, 'title')
                elif hasattr(o, 'name'):
                    label = getattr(o, 'name')
                elif hasattr(o, 'full_name'):
                    label = getattr(o, 'full_name')
                else:
                    label = str(o)
                print('-', getattr(o, 'id', '?'), label)
        found = True

if not found:
    print('\nNo exact-model-name matches; searching by substring...')
    for m in apps.get_models():
        lname = m.__name__.lower()
        if 'election' in lname or 'position' in lname or 'candidate' in lname:
            qs = m.objects.all()
            print('\n=== %s.%s (count=%s) ===' % (m._meta.app_label, m.__name__, qs.count()))
            for o in qs:
                label = getattr(o, 'title', getattr(o, 'name', str(o)))
                print('-', getattr(o, 'id', '?'), label)
