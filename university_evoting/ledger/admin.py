from django.contrib import admin

try:
    from . import models as _models
    for name in dir(_models):
        obj = getattr(_models, name)
        try:
            if hasattr(obj, "_meta"):
                admin.site.register(obj)
        except Exception:
            continue
except Exception:
    pass
