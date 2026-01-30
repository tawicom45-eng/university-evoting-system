# Election List Page - Quick Reference Guide

## What Was Delivered

✅ **election_list.html** - 861 lines  
✅ **Modern JavaScript** - Robust, production-ready  
✅ **Real-time API integration** - Auto-refresh every 30 seconds  
✅ **Search & Filter** - Client-side with backend ready  
✅ **Error Handling** - Comprehensive try/catch blocks  
✅ **Responsive Design** - Mobile, tablet, desktop  
✅ **Security** - CSRF token protection  

---

## Quick Start - Backend Implementation

### Step 1: Create Django View (2 minutes)

**File:** `accounts/views.py` or `elections/views.py`

```python
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from elections.models import Election
from django.utils import timezone

@login_required
@require_http_methods(['GET'])
def get_elections_list(request):
    try:
        elections = Election.objects.all()
        elections_data = []
        
        for election in elections:
            now = timezone.now()
            
            # Determine status
            if election.start_date <= now <= election.end_date:
                status = 'active'
            elif election.start_date > now:
                status = 'upcoming'
            else:
                status = 'completed'
            
            # Check if user voted
            has_voted = hasattr(election, 'votes') and \
                       election.votes.filter(voter=request.user).exists()
            
            # Calculate stats
            votes_cast = election.votes.count() if hasattr(election, 'votes') else 0
            voters_count = getattr(election, 'eligible_voters', 0)
            if hasattr(election, 'eligible_voters'):
                voters_count = election.eligible_voters.count()
            
            participation_rate = 0
            if voters_count > 0:
                participation_rate = round((votes_cast / voters_count) * 100)
            
            elections_data.append({
                'id': election.id,
                'title': election.title,
                'status': status,
                'description': election.description or '',
                'start_date': election.start_date.strftime('%Y-%m-%d'),
                'end_date': election.end_date.strftime('%Y-%m-%d'),
                'candidates_count': election.candidates.count() if hasattr(election, 'candidates') else 0,
                'votes_cast': votes_cast,
                'participation_rate': participation_rate,
                'voters_count': voters_count,
                'has_voted': has_voted,
            })
        
        return JsonResponse(elections_data, safe=False)
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
```

### Step 2: Add URL Route (1 minute)

**File:** `accounts/urls.py` or `elections/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    # ... existing URLs ...
    path('api/elections/list/', views.get_elections_list, name='api_elections_list'),
]
```

### Step 3: Verify Settings (1 minute)

**File:** `settings.py`

```python
# Ensure CSRF middleware is enabled
MIDDLEWARE = [
    # ...
    'django.middleware.csrf.CsrfViewMiddleware',
    # ...
]

# CSRF Cookie settings
CSRF_COOKIE_HTTPONLY = False  # Allow JavaScript to read token
```

---

## Testing the Integration

### Using Browser DevTools

1. Open page in browser
2. Open Developer Console (F12)
3. Check Network tab for API call
4. Should see GET request to `/api/elections/list/`
5. Response should be JSON array

### Using curl

```bash
# Get CSRF token first
curl -c cookies.txt http://localhost:8000/login/

# Fetch elections with token
curl -b cookies.txt \
  -H "X-CSRFToken: YOUR_TOKEN" \
  http://localhost:8000/api/elections/list/
```

### Using Postman

1. Create GET request to `http://localhost:8000/api/elections/list/`
2. Add header: `X-CSRFToken: [your-csrf-token]`
3. Cookie: `csrftoken=[your-csrf-token]`
4. Send and verify JSON response

---

## Response Format

**Required JSON Structure:**

```json
[
    {
        "id": 1,
        "title": "Election Name",
        "status": "active",
        "description": "Description",
        "start_date": "2026-01-20",
        "end_date": "2026-01-27",
        "candidates_count": 12,
        "votes_cast": 1089,
        "participation_rate": 87,
        "voters_count": 1250,
        "has_voted": false
    }
]
```

**Field Details:**

| Field | Type | Example | Required |
|-------|------|---------|----------|
| id | Integer | 1 | ✅ Yes |
| title | String | "Student Council" | ✅ Yes |
| status | String | "active" | ✅ Yes |
| description | String | "Vote for..." | ✅ Yes |
| start_date | Date | "2026-01-20" | ✅ Yes |
| end_date | Date | "2026-01-27" | ✅ Yes |
| candidates_count | Integer | 12 | ✅ Yes |
| votes_cast | Integer | 1089 | ✅ Yes |
| participation_rate | Integer | 87 | ✅ Yes |
| voters_count | Integer | 1250 | ✅ Yes |
| has_voted | Boolean | false | ✅ Yes |

---

## Frontend Features

### Search
- Real-time filtering by election name
- Case-insensitive
- Works with any election field

### Filtering
```
All Elections    → Show all
Active           → status = 'active', 'ongoing', 'in-progress'
Upcoming         → status = 'upcoming', 'future'
Completed        → status = 'completed', 'closed', 'finished'
```

### Auto-Refresh
- Fetches data every 30 seconds
- No user action required
- Shows loading spinner
- Updates vote counts

### Error Handling
- Network errors caught
- User-friendly error messages
- Auto-dismiss after 5 seconds
- Manual close option

---

## Status Field Values

**The page recognizes these status values:**

```
ACTIVE:
- 'active'
- 'ongoing'
- 'in-progress'

UPCOMING:
- 'upcoming'
- 'future'

COMPLETED:
- 'completed'
- 'closed'
- 'finished'
```

**Examples in code:**
```python
# Active - voting is happening now
if election.start_date <= now <= election.end_date:
    status = 'active'

# Upcoming - voting hasn't started yet
elif election.start_date > now:
    status = 'upcoming'

# Completed - voting has ended
else:
    status = 'completed'
```

---

## Common Issues & Solutions

### Issue: "Failed to load elections"
```
✓ Check API endpoint URL is correct
✓ Verify CSRF token in cookies
✓ Check browser console for errors
✓ Test endpoint with curl or Postman
✓ Verify user is authenticated
```

### Issue: CORS error
```
✓ Add credentials: 'same-origin' to fetch
✓ Ensure API is on same domain
✓ Check Django CSRF settings
```

### Issue: Buttons not working
```
✓ Verify action button URLs are correct
✓ Check has_voted field is boolean
✓ Ensure status values are recognized
```

### Issue: Search not filtering
```
✓ Verify election titles have content
✓ Check search input event listener works
✓ Clear browser cache
✓ Test in console: allElections
```

### Issue: Auto-refresh not working
```
✓ Check setInterval in DevTools
✓ Verify fetchElections is called
✓ Check for JavaScript errors
✓ Verify API endpoint returns data
```

---

## Performance Tips

### Optimize Database Queries

```python
# Use select_related for foreign keys
elections = Election.objects.select_related('category')

# Use prefetch_related for reverse relations
elections = Election.objects.prefetch_related('candidates', 'votes')

# Filter early to reduce dataset
elections = Election.objects.filter(
    archived=False
).select_related('category')
```

### Cache the Response (Optional)

```python
from django.views.decorators.cache import cache_page

@cache_page(60)  # Cache for 60 seconds
@login_required
def get_elections_list(request):
    # ...
```

### Reduce Response Size

```python
# Only return necessary fields
elections_data.append({
    'id': election.id,
    'title': election.title,
    # ... minimal fields
})
```

---

## Security Checklist

- [ ] CSRF token validation enabled
- [ ] Login required enforced
- [ ] X-CSRFToken header checked
- [ ] No sensitive data in response
- [ ] User voting status isolated
- [ ] XSS prevention (Django templates)
- [ ] SQL injection prevention (ORM)
- [ ] HTTPS configured (production)
- [ ] Rate limiting considered
- [ ] Logging enabled

---

## Files Reference

### Frontend
- **Template:** `university_evoting/templates/accounts/election_list.html`
- **Size:** 861 lines
- **Base:** Extends `univote_base_modern.html`

### Backend Documentation
- **Implementation:** `ELECTION_LIST_BACKEND_IMPLEMENTATION.md`
- **Integration:** `ELECTION_LIST_INTEGRATION_SUMMARY.md`

### Required API
- **Endpoint:** `GET /api/elections/list/`
- **Name:** `api_elections_list`
- **Auth:** login_required
- **CSRF:** Required

---

## Implementation Time Estimate

| Task | Time |
|------|------|
| Create Django view | 10 min |
| Add URL routing | 5 min |
| Verify CSRF settings | 5 min |
| Test with curl/Postman | 10 min |
| Test in browser | 10 min |
| Deploy to production | 5 min |
| **Total** | **~45 min** |

---

## Next Steps

1. ✅ Read `ELECTION_LIST_BACKEND_IMPLEMENTATION.md` for details
2. ✅ Create Django view with provided code
3. ✅ Add URL route to urls.py
4. ✅ Verify database models have required fields
5. ✅ Test API endpoint with curl
6. ✅ Visit page in browser and verify loading works
7. ✅ Test search and filtering
8. ✅ Test on mobile device
9. ✅ Deploy to production

---

## Support Resources

- **Full Backend Guide:** `ELECTION_LIST_BACKEND_IMPLEMENTATION.md`
- **Integration Overview:** `ELECTION_LIST_INTEGRATION_SUMMARY.md`
- **Frontend Code:** Lines 1-861 of `election_list.html`
- **Django Docs:** https://docs.djangoproject.com/
- **Fetch API:** https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API

---

## Success Metrics

When working correctly, you should see:

- ✅ Elections loaded in grid layout
- ✅ Each card shows title, stats, dates, buttons
- ✅ Active elections show "Vote Now" button
- ✅ Upcoming elections show "Coming Soon"
- ✅ Completed elections show "View Results"
- ✅ Search filters elections in real-time
- ✅ Filter buttons work correctly
- ✅ Page auto-refreshes every 30 seconds
- ✅ No JavaScript errors in console
- ✅ Responsive on mobile/tablet/desktop

---

## Troubleshooting Command Cheatsheet

```bash
# Test API endpoint
curl http://localhost:8000/api/elections/list/ \
  -H "X-CSRFToken: YOUR_TOKEN" \
  -b "csrftoken=YOUR_TOKEN"

# Check Django migrations
python manage.py showmigrations elections

# Run Django server
python manage.py runserver

# Check for syntax errors in view
python manage.py shell -c "from accounts.views import get_elections_list; print('OK')"

# Test in Django shell
python manage.py shell
>>> from elections.models import Election
>>> Election.objects.count()
>>> list(Election.objects.values('id', 'title', 'status'))
```

---

## Contact & Questions

For implementation questions, refer to:
1. Backend Implementation Guide (detailed code examples)
2. Integration Summary (architecture overview)
3. Django documentation (framework specifics)
4. Frontend code comments (JavaScript logic)

---

**Status:** ✅ Production Ready  
**Last Updated:** January 26, 2026  
**Version:** 1.0.0
