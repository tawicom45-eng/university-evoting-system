from django.contrib import admin

try:
    # safe import if models exist
    from . import models as _models
    # Register any models if present
    for name in dir(_models):
        obj = getattr(_models, name)
        try:
            if hasattr(obj, "_meta"):
                admin.site.register(obj)
        except Exception:
            continue
except Exception:
    # no models to register
    pass
