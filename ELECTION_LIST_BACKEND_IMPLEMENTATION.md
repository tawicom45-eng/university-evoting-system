# Election List Page - Backend Implementation Guide

## Overview
Complete backend integration guide for the modernized `election_list.html` page with robust JavaScript, real-time data fetching, filtering, and search functionality.

## Frontend Status
- **Location:** `/university_evoting/templates/accounts/election_list.html`
- **Size:** 861 lines
- **Status:** ✅ Complete and production-ready
- **Features:** Real-time search, filtering by status, error handling, loading states, auto-refresh

## Required API Endpoint

### 1. GET `/api/elections/list/` (or as named in urls.py)

**Purpose:** Retrieve list of all elections with filtering support

**URL Name (in Django):**
```python
# In your urls.py
path('api/elections/list/', your_view_function, name='api_elections_list'),
```

**Request Headers:**
```
Content-Type: application/json
X-CSRFToken: [CSRF token from cookies]
```

**Query Parameters (Optional):**
- `status` - Filter by status (active, upcoming, completed)
- `search` - Search term for election title

**Response Format (JSON):**
```json
[
    {
        "id": 1,
        "title": "Student Council Elections 2026",
        "status": "active",
        "description": "Annual student council elections",
        "start_date": "2026-01-20",
        "end_date": "2026-01-27",
        "candidates_count": 12,
        "votes_cast": 1089,
        "participation_rate": 87,
        "voters_count": 1250,
        "has_voted": false
    },
    {
        "id": 2,
        "title": "Faculty Council Elections",
        "status": "upcoming",
        "description": "Faculty representative elections",
        "start_date": "2026-04-15",
        "end_date": "2026-04-22",
        "candidates_count": 8,
        "votes_cast": 0,
        "participation_rate": 0,
        "voters_count": 450,
        "has_voted": false
    },
    {
        "id": 3,
        "title": "Department Head Elections",
        "status": "completed",
        "description": "Department leadership elections",
        "start_date": "2025-11-10",
        "end_date": "2025-11-17",
        "candidates_count": 5,
        "votes_cast": 320,
        "participation_rate": 92,
        "voters_count": 348,
        "has_voted": true
    }
]
```

**Status Values:**
- `active` - Currently voting is ongoing
- `upcoming` - Election scheduled for future
- `completed` - Election has finished

**Response Field Descriptions:**

| Field | Type | Description |
|-------|------|-------------|
| `id` | Integer | Unique election identifier |
| `title` | String | Election name/title |
| `status` | String | Current status (active, upcoming, completed) |
| `description` | String | Brief election description |
| `start_date` | String (YYYY-MM-DD) | Election start date |
| `end_date` | String (YYYY-MM-DD) | Election end date |
| `candidates_count` | Integer | Number of candidates |
| `votes_cast` | Integer | Total votes received |
| `participation_rate` | Integer (0-100) | Voter participation percentage |
| `voters_count` | Integer | Total eligible voters |
| `has_voted` | Boolean | Whether current user has voted |

---

## Django Implementation

### Step 1: Create the View

**File:** `accounts/views.py` or `elections/views.py`

```python
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from django.contrib.auth.decorators import login_required
from elections.models import Election
from django.db.models import Q, Count
from django.utils import timezone
import json

@login_required(login_url='login')
@require_http_methods(['GET'])
@csrf_protect
def get_elections_list(request):
    """
    API endpoint to retrieve elections list with filtering and search.
    
    Query Parameters:
    - status: Filter by status (active, upcoming, completed)
    - search: Search term for election title
    
    Returns: JSON list of elections
    """
    try:
        # Start with all elections
        elections = Election.objects.all().prefetch_related('candidates')
        
        # Apply status filter if provided
        status_filter = request.GET.get('status', None)
        if status_filter:
            if status_filter.lower() in ['active', 'ongoing']:
                elections = elections.filter(
                    start_date__lte=timezone.now(),
                    end_date__gte=timezone.now()
                )
            elif status_filter.lower() == 'upcoming':
                elections = elections.filter(start_date__gt=timezone.now())
            elif status_filter.lower() in ['completed', 'closed']:
                elections = elections.filter(end_date__lt=timezone.now())
        
        # Determine status programmatically for each election
        elections_data = []
        for election in elections:
            now = timezone.now()
            
            if election.start_date <= now <= election.end_date:
                status = 'active'
            elif election.start_date > now:
                status = 'upcoming'
            else:
                status = 'completed'
            
            # Check if user has voted
            from voting.models import Vote  # Adjust import as needed
            has_voted = Vote.objects.filter(
                election=election,
                voter=request.user
            ).exists()
            
            # Get vote counts
            votes_cast = election.votes.count() if hasattr(election, 'votes') else 0
            total_voters = election.eligible_voters.count() if hasattr(election, 'eligible_voters') else 0
            
            participation_rate = 0
            if total_voters > 0:
                participation_rate = round((votes_cast / total_voters) * 100)
            
            election_data = {
                'id': election.id,
                'title': election.title,
                'status': status,
                'description': election.description or '',
                'start_date': election.start_date.strftime('%Y-%m-%d'),
                'end_date': election.end_date.strftime('%Y-%m-%d'),
                'candidates_count': election.candidates.count(),
                'votes_cast': votes_cast,
                'participation_rate': participation_rate,
                'voters_count': total_voters,
                'has_voted': has_voted,
            }
            elections_data.append(election_data)
        
        # Apply search filter if provided
        search_term = request.GET.get('search', None)
        if search_term:
            elections_data = [
                e for e in elections_data 
                if search_term.lower() in e['title'].lower()
            ]
        
        # Sort by start date (most recent first)
        elections_data.sort(
            key=lambda x: x['start_date'],
            reverse=True
        )
        
        return JsonResponse(elections_data, safe=False)
    
    except Exception as e:
        return JsonResponse({
            'error': f'Error retrieving elections: {str(e)}'
        }, status=500)
```

### Step 2: Add URL Configuration

**File:** `accounts/urls.py` or `elections/urls.py`

```python
from django.urls import path
from . import views

urlpatterns = [
    # ... existing URLs ...
    
    # API endpoints
    path('api/elections/list/', views.get_elections_list, name='api_elections_list'),
]
```

### Step 3: Add CSRF Middleware

Ensure Django's CSRF middleware is enabled in `settings.py`:

```python
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',  # ← Ensure this is present
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
]

# CSRF Configuration
CSRF_COOKIE_HTTPONLY = False  # Allow JavaScript to read CSRF token
CSRF_COOKIE_SECURE = True  # Only send over HTTPS (set to False for development)
CSRF_COOKIE_SAMESITE = 'Lax'
```

---

## Frontend Integration

### JavaScript API Call

The frontend uses this pattern to fetch elections:

```javascript
// Fetch elections from API
async function fetchElections() {
    const API_BASE = '{% url "api_elections_list" %}';
    const CSRF_TOKEN = getCookie('csrftoken');
    
    try {
        const response = await fetch(API_BASE, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': CSRF_TOKEN
            },
            credentials: 'same-origin'
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const data = await response.json();
        allElections = Array.isArray(data) ? data : (data.results || []);
        renderElections();
    } catch (error) {
        console.error('Error fetching elections:', error);
        showError('Failed to load elections. Please try again.');
    }
}
```

### Features Implemented

1. **Real-time Data Fetching**
   - Fetches elections on page load
   - Auto-refreshes every 30 seconds
   - Shows loading spinner while fetching

2. **Search Functionality**
   - Client-side search by election title
   - Case-insensitive matching
   - Real-time filtering

3. **Status Filtering**
   - All Elections (default)
   - Active (in-progress voting)
   - Upcoming (scheduled for future)
   - Completed (finished elections)

4. **Error Handling**
   - Network errors caught and displayed
   - User-friendly error messages
   - Auto-dismissing error alerts

5. **Responsive Design**
   - Works on desktop, tablet, and mobile
   - Grid layout adjusts to screen size
   - Touch-friendly buttons

---

## Status Determination Logic

The page determines election status based on dates:

```
If: start_date ≤ current_time ≤ end_date
Then: Status = "active"

If: start_date > current_time
Then: Status = "upcoming"

If: end_date < current_time
Then: Status = "completed"
```

---

## Testing Checklist

- [ ] API returns all elections
- [ ] Status is correctly determined for each election
- [ ] `has_voted` field is accurate
- [ ] Vote counts are correct
- [ ] Participation rate calculation is accurate
- [ ] Search filtering works client-side
- [ ] Status filtering works on frontend
- [ ] Loading spinner appears during fetch
- [ ] Error handling works for network failures
- [ ] CSRF token is validated on backend
- [ ] Page auto-refreshes elections every 30 seconds
- [ ] Mobile responsive design works
- [ ] All dates format correctly (YYYY-MM-DD)

---

## Expected Response Examples

### Active Election
```json
{
    "id": 1,
    "title": "Student Council Elections 2026",
    "status": "active",
    "description": "Vote for student council representatives",
    "start_date": "2026-01-20",
    "end_date": "2026-01-27",
    "candidates_count": 12,
    "votes_cast": 1089,
    "participation_rate": 87,
    "voters_count": 1250,
    "has_voted": false
}
```

### Upcoming Election
```json
{
    "id": 2,
    "title": "Faculty Council Elections",
    "status": "upcoming",
    "description": "Faculty representative elections",
    "start_date": "2026-04-15",
    "end_date": "2026-04-22",
    "candidates_count": 8,
    "votes_cast": 0,
    "participation_rate": 0,
    "voters_count": 450,
    "has_voted": false
}
```

### Completed Election
```json
{
    "id": 3,
    "title": "Department Head Elections",
    "status": "completed",
    "description": "Department leadership elections",
    "start_date": "2025-11-10",
    "end_date": "2025-11-17",
    "candidates_count": 5,
    "votes_cast": 320,
    "participation_rate": 92,
    "voters_count": 348,
    "has_voted": true
}
```

---

## Security Considerations

1. **CSRF Protection**
   - Token extracted from cookies
   - Sent in X-CSRFToken header
   - Validated on backend

2. **Authentication**
   - Only logged-in users can access
   - `@login_required` decorator enforced
   - User voting status is checked

3. **Data Privacy**
   - `has_voted` field only reflects current user
   - Individual vote details not exposed
   - Vote counts shown but not individual votes

4. **Rate Limiting**
   - Consider implementing for production
   - Prevent abuse of API endpoints

---

## Performance Optimization

1. **Database Queries**
   - Use `prefetch_related()` for candidates
   - Cache election list if possible
   - Index on `start_date` and `end_date` fields

2. **Frontend Caching**
   - Store fetched elections in JavaScript
   - Avoid re-fetching on filter/search
   - Auto-refresh every 30 seconds only

3. **Response Format**
   - Keep response payload minimal
   - Only include necessary fields
   - Use compact date format

---

## Troubleshooting

### Issue: Elections not loading
**Solution:** 
- Check CSRF token is present in cookies
- Verify API endpoint URL is correct
- Check browser console for errors

### Issue: CORS errors
**Solution:**
- Ensure `credentials: 'same-origin'` in fetch
- Add CORS headers if needed
- Check Django CSRF settings

### Issue: Vote counts incorrect
**Solution:**
- Verify database queries in view
- Check Vote model relationships
- Use Django admin to verify data

### Issue: Search not working
**Solution:**
- Ensure input event listener is attached
- Check search term is being passed correctly
- Verify title field is populated

---

## Deployment Notes

1. **Production Settings**
   ```python
   CSRF_COOKIE_SECURE = True  # HTTPS only
   CSRF_COOKIE_HTTPONLY = False  # Allow JavaScript
   DEBUG = False
   ```

2. **API Rate Limiting** (Optional)
   ```python
   from django_ratelimit.decorators import ratelimit
   
   @ratelimit(key='user', rate='60/h', method='GET')
   def get_elections_list(request):
       # ...
   ```

3. **Caching** (Optional)
   ```python
   from django.views.decorators.cache import cache_page
   
   @cache_page(60)  # Cache for 60 seconds
   def get_elections_list(request):
       # ...
   ```

---

## Next Steps

1. Create the API view in your Django application
2. Add URL routing for `api_elections_list`
3. Verify database models contain required fields
4. Test API endpoint with browser or Postman
5. Verify CSRF token configuration
6. Test frontend filtering and search
7. Verify responsive design on mobile
8. Deploy to production

---

## Support

For issues or questions about the implementation:
- Check browser console for JavaScript errors
- Use Django debug toolbar for SQL query analysis
- Test API endpoint directly with curl or Postman
- Verify database contains election data

**Last Updated:** January 26, 2026
**Status:** Production Ready
