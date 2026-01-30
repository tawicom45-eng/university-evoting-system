# Backend API Implementation Guide

## Quick Start - 3 Endpoints to Implement

### Endpoint 1: GET /api/election-closed-data/

**Purpose:** Fetch election statistics and results

**Response Format:**
```json
{
  "total_voters": 1250,
  "votes_cast": 1089,
  "turnout_rate": 87,
  "invalid_votes": 161,
  "results": [
    {
      "position": "President",
      "winner": "Sarah Johnson",
      "votes": 491,
      "percentage": 45.2
    },
    {
      "position": "Vice President",
      "winner": "Michael Chen",
      "votes": 421,
      "percentage": 38.7
    },
    {
      "position": "Secretary",
      "winner": "Emma Williams",
      "votes": 569,
      "percentage": 52.3
    },
    {
      "position": "Treasurer",
      "winner": "David Martinez",
      "votes": 452,
      "percentage": 41.5
    }
  ]
}
```

**Implementation (Django):**
```python
from rest_framework.views import APIView
from rest_framework.response import Response
from django.views.decorators.csrf import csrf_protect

class ElectionClosedDataView(APIView):
    @csrf_protect
    def get(self, request):
        # Get election data from database
        election = Election.objects.filter(status='CLOSED').latest('end_date')
        
        total_voters = User.objects.filter(eligible_to_vote=True).count()
        total_votes = Vote.objects.filter(election=election).count()
        turnout = (total_votes / total_voters * 100) if total_voters > 0 else 0
        invalid = Vote.objects.filter(election=election, is_valid=False).count()
        
        # Get results
        results = []
        for result in Result.objects.filter(election=election):
            results.append({
                'position': result.position.name,
                'winner': result.candidate.full_name,
                'votes': result.votes,
                'percentage': round((result.votes / total_votes * 100), 1)
            })
        
        return Response({
            'total_voters': total_voters,
            'votes_cast': total_votes,
            'turnout_rate': round(turnout, 1),
            'invalid_votes': invalid,
            'results': results
        })
```

**URL Configuration:**
```python
path('api/election-closed-data/', ElectionClosedDataView.as_view(), 
     name='api_election_closed_data'),
```

---

### Endpoint 2: POST /api/election-results-download/

**Purpose:** Generate and download results PDF

**Response:** PDF file blob

**Implementation (Django):**
```python
from django.http import FileResponse
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from io import BytesIO

class ElectionResultsDownloadView(APIView):
    @csrf_protect
    def post(self, request):
        election = Election.objects.filter(status='CLOSED').latest('end_date')
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []
        
        # Add title
        title = Paragraph("Election Results Report", styles['Heading1'])
        elements.append(title)
        
        # Add results table
        data = [['Position', 'Winner', 'Votes', 'Percentage']]
        results = Result.objects.filter(election=election).order_by('-votes')
        
        for result in results:
            votes = result.votes
            total = Vote.objects.filter(election=election, is_valid=True).count()
            percentage = (votes / total * 100) if total > 0 else 0
            data.append([
                result.position.name,
                result.candidate.full_name,
                str(votes),
                f"{percentage:.1f}%"
            ])
        
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10b981')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(table)
        
        doc.build(elements)
        buffer.seek(0)
        
        return FileResponse(buffer, as_attachment=True, 
                          filename='election-results.pdf',
                          content_type='application/pdf')
```

**URL Configuration:**
```python
path('api/election-results-download/', ElectionResultsDownloadView.as_view(),
     name='api_election_results_download'),
```

---

### Endpoint 3: POST /api/election-certificate/

**Purpose:** Generate and download voting certificate

**Response:** PDF file blob

**Implementation (Django):**
```python
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from datetime import datetime

class ElectionCertificateView(APIView):
    @csrf_protect
    def post(self, request):
        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        
        width, height = letter
        
        # Draw certificate
        c.setFont("Helvetica-Bold", 28)
        c.drawCentredString(width/2, height-100, 
                           "Certificate of Participation")
        
        c.setFont("Helvetica", 12)
        c.drawCentredString(width/2, height-180, 
                           f"User: {request.user.get_full_name()}")
        
        c.setFont("Helvetica", 11)
        c.drawCentredString(width/2, height-220,
            "This certifies that you participated in the University Elections")
        c.drawCentredString(width/2, height-240,
            "Your vote has been recorded securely and counted in the election results.")
        
        c.setFont("Helvetica", 10)
        c.drawCentredString(width/2, height-300,
            f"Date: {datetime.now().strftime('%B %d, %Y')}")
        
        c.save()
        buffer.seek(0)
        
        return FileResponse(buffer, as_attachment=True,
                          filename='voting-certificate.pdf',
                          content_type='application/pdf')
```

**URL Configuration:**
```python
path('api/election-certificate/', ElectionCertificateView.as_view(),
     name='api_election_certificate'),
```

---

## Complete urls.py Addition

Add these to your `accounts/urls.py` or API `urls.py`:

```python
from django.urls import path
from .views import (
    ElectionClosedDataView,
    ElectionResultsDownloadView,
    ElectionCertificateView,
)

urlpatterns = [
    # ... existing URLs ...
    
    # Election Closed API endpoints
    path('api/election-closed-data/', ElectionClosedDataView.as_view(),
         name='api_election_closed_data'),
    path('api/election-results-download/', ElectionResultsDownloadView.as_view(),
         name='api_election_results_download'),
    path('api/election-certificate/', ElectionCertificateView.as_view(),
         name='api_election_certificate'),
]
```

---

## Frontend JavaScript Flow

```javascript
// Page loads
window.addEventListener('DOMContentLoaded', () => {
    loadElectionData();
});

// Function flow:
// 1. Get CSRF token from cookies
// 2. Send GET request to /api/election-closed-data/
// 3. Receive JSON response
// 4. Update DOM with stats and results
// 5. Show alert if error

// On download click:
// 1. Get CSRF token from cookies
// 2. Send POST request to /api/election-results-download/
// 3. Receive PDF blob
// 4. Trigger browser download
// 5. Show alert on success/error
```

---

## CSRF Token Headers

All POST requests include:
```javascript
headers: {
    'Content-Type': 'application/json',
    'X-CSRFToken': csrftoken
}
```

Make sure your Django CSRF middleware is enabled.

---

## Testing Checklist

- [ ] `GET /api/election-closed-data/` returns correct JSON
- [ ] `POST /api/election-results-download/` returns PDF blob
- [ ] `POST /api/election-certificate/` returns PDF blob
- [ ] CSRF token validation works
- [ ] Error handling returns proper status codes
- [ ] PDFs generate without errors
- [ ] Browser downloads work correctly
- [ ] Alert messages display

---

## Error Handling

Frontend expects:
- 200: Success
- 400: Bad request
- 401: Unauthorized
- 500: Server error

All errors will show `alert('Error: [message]')` on frontend.

---

## Requirements

Install these Python packages:
```
pip install reportlab
pip install django
pip install djangorestframework
```

---

## Time Estimate

- Implement 3 views: 1-2 hours
- Test endpoints: 30 minutes
- Test downloads: 30 minutes
- Total: 2-3 hours

---

Status: ✅ Ready for backend implementation
Frontend waiting for: 3 API endpoints
