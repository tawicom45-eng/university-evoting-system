from django.apps import apps
from pprint import pprint

for name in ('Election','Position','Candidate'):
    models = [m for m in apps.get_models() if m.__name__==name]
    if not models:
        print('\nNo model named', name)
        continue
    m = models[0]
    print('\nModel:', m)
    fields = []
    for f in m._meta.get_fields():
        try:
            fields.append((f.name, f.get_internal_type(), getattr(f, 'null', False)))
        except Exception:
            fields.append((f.name, type(f), None))
    pprint(fields)
