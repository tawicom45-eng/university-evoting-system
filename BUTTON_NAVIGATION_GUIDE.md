# Transparency Report Button Navigation Guide

## Overview

This document describes the complete navigation flow for all buttons in the Transparency Report system. Each button now links to corresponding JavaScript-powered pages that provide enhanced functionality and user experience.

---

## 📄 Page Structure

### 1. **transparency_report.html** (Main Report Dashboard)
**Path:** `/accounts/transparency-report/`

This is the main transparency report hub containing:
- Statistics dashboard with 4 metrics
- Search box for real-time filtering
- 4 filter buttons (All, Voting, Security, Audit)
- Report cards with View and Export buttons
- Audit logs viewer

### 2. **report_detail.html** (Individual Report Details)
**Path:** `/accounts/report-detail/?id={report_id}`

Displays comprehensive details for a single report:
- Full report information with custom rendering by type
- Download and Print options
- Breadcrumb navigation
- Related metrics and analysis
- Support contact information

### 3. **filtered_reports.html** (Filtered Report List)
**Path:** `/accounts/filtered-reports/?type={voting|security|audit}`

Shows all reports filtered by type:
- List of all reports matching the filter
- Quick action buttons (View, Export)
- Report count and statistics
- Filter information displayed in header

### 4. **export_complete.html** (Export Success Page)
**Path:** `/accounts/export-complete/?report_id={id}&name={name}`

Confirmation page after successful PDF export:
- Success message with animation
- Report information
- Next action recommendations
- Auto-redirect to main reports (5 seconds)

---

## 🔘 Button Navigation Flows

### Filter Buttons

#### "All" Button
```
User clicks "All" button
    ↓
filterReports('all', this) called
    ↓
Active state updated (green highlight)
    ↓
Reports filtered to show all 6 reports
    ↓
Toast notification: "Showing 6 reports"
    ↓
500ms delay
    ↓
Navigate to: /accounts/transparency-report/
```

**Code:**
```javascript
onclick="transparencyReportController && transparencyReportController.filterReports('all', this)"
```

#### "Voting" Button
```
User clicks "Voting" button
    ↓
filterReports('voting', this) called
    ↓
Active state updated
    ↓
Reports filtered to show 2 voting reports
    ↓
Toast notification: "Showing 2 voting reports"
    ↓
500ms delay
    ↓
Navigate to: /accounts/filtered-reports/?type=voting
```

**Code:**
```javascript
onclick="transparencyReportController && transparencyReportController.filterReports('voting', this)"
```

#### "Security" Button
```
User clicks "Security" button
    ↓
filterReports('security', this) called
    ↓
Active state updated
    ↓
Reports filtered to show 2 security reports
    ↓
Toast notification: "Showing 2 security reports"
    ↓
500ms delay
    ↓
Navigate to: /accounts/filtered-reports/?type=security
```

#### "Audit" Button
```
User clicks "Audit" button
    ↓
filterReports('audit', this) called
    ↓
Active state updated
    ↓
Reports filtered to show 2 audit reports
    ↓
Toast notification: "Showing 2 audit reports"
    ↓
500ms delay
    ↓
Navigate to: /accounts/filtered-reports/?type=audit
```

### View Buttons (Report Cards)

```
User clicks "View" button on report card
    ↓
viewReport(reportId) called with specific report ID
    ↓
Report found in state.reports array
    ↓
Toast notification: "Opening: January 2026 Election Results"
    ↓
Analytics logged: {
    action: 'report_viewed',
    report_id: 'vote_001',
    report_name: 'January 2026 Election Results',
    report_type: 'voting'
}
    ↓
300ms delay for UX feedback
    ↓
Navigate to: /accounts/report-detail/?id={report_id}
    ↓
report_detail.html loads with:
    - Report icon and name in header
    - Breadcrumb shows report name
    - Dynamic content based on report type:
        * Voting: Statistics table, turnout progress, voting metrics
        * Security: Vulnerability info, compliance score, audit details
        * Audit: Issue count, verification status, audit findings
    - Download PDF button
    - Print Report button
    - Navigation buttons (Back, Back to Reports)
```

**Code:**
```javascript
onclick="transparencyReportController && transparencyReportController.viewReport('${report.id}'); return false;"
```

### Export Buttons (Report Cards)

```
User clicks "Export" button on report card
    ↓
exportReport(reportId) called
    ↓
Report validation:
    - Find report in state.reports
    - Check if report exists
    ↓
Toast notification: "Exporting {report_name}..."
    ↓
POST request to /api/accounts/transparency/export-pdf/
    Payload: { report_id: "vote_001" }
    ↓
Response handling:
    ├─ Success (200 OK):
    │   ├─ Blob data received (PDF file)
    │   ├─ Create object URL from blob
    │   ├─ Create temporary <a> element
    │   ├─ Set href and download attributes
    │   ├─ Trigger click (download file)
    │   │   Filename: report_{report_id}_{YYYY-MM-DD}.pdf
    │   │   Example: report_vote_001_2026-01-26.pdf
    │   ├─ Clean up object URL
    │   ├─ Toast notification: "✓ Report exported successfully!"
    │   ├─ Analytics logged: {
    │   │    action: 'report_exported',
    │   │    report_id: 'vote_001',
    │   │    report_name: '...',
    │   │    format: 'pdf'
    │   │  }
    │   ├─ 1000ms delay
    │   └─ Navigate to: /accounts/export-complete/?report_id={id}&name={name}
    │       ↓
    │       export_complete.html loads with:
    │       ├─ Success icon with animation (✓)
    │       ├─ "Export Successful!" title
    │       ├─ Report name and export details
    │       ├─ Next steps information
    │       ├─ Action buttons:
    │       │   ├─ View Report (links back to report detail)
    │       │   └─ Back to Reports (links to transparency_report.html)
    │       └─ 5-second countdown auto-redirect to transparency_report.html
    │
    └─ Error (non-200):
        ├─ Toast notification: "Failed to export report. Please try again."
        └─ Analytics logged: {
             action: 'report_export_failed',
             report_id: 'vote_001',
             status: 404
           }
```

**Code:**
```javascript
onclick="transparencyReportController && transparencyReportController.exportReport('${report.id}'); return false;"
```

### Search Box

```
User types in search box
    ↓
searchReports(value) called on every keystroke (onkeyup)
    ↓
Search term converted to lowercase
    ↓
Filter reports by:
    - Report name contains search term
    - OR report type contains search term
    ↓
Filtered results displayed immediately (real-time)
    ↓
If search term length > 0:
    Analytics logged: {
        action: 'search_performed',
        query: 'election'
    }
    ↓
Example searches:
    "election" → Shows voting reports with "election" in name
    "security" → Shows security audit reports
    "january" → Shows "January 2026 Election Results"
    "" (clear) → Shows all current filtered reports
```

**Code:**
```javascript
onkeyup="transparencyReportController && transparencyReportController.searchReports(this.value)"
```

---

## 📊 Navigation Map

```
transparency_report.html (Main Dashboard)
├── Filter "All" Button → /accounts/transparency-report/ (refresh)
├── Filter "Voting" Button → /accounts/filtered-reports/?type=voting
├── Filter "Security" Button → /accounts/filtered-reports/?type=security
├── Filter "Audit" Button → /accounts/filtered-reports/?type=audit
├── Search Box (Real-time filtering on main page)
├── View Button (Card 1) → /accounts/report-detail/?id=vote_001
├── View Button (Card 2) → /accounts/report-detail/?id=vote_002
├── View Button (Card 3) → /accounts/report-detail/?id=sec_001
├── View Button (Card 4) → /accounts/report-detail/?id=sec_002
├── View Button (Card 5) → /accounts/report-detail/?id=audit_001
├── View Button (Card 6) → /accounts/report-detail/?id=audit_002
├── Export Button (Card 1) → /accounts/export-complete/?report_id=vote_001&name=...
├── Export Button (Card 2) → /accounts/export-complete/?report_id=vote_002&name=...
└── ... (same pattern for remaining cards)

filtered_reports.html (?type=voting|security|audit)
├── View Button → /accounts/report-detail/?id=...
├── Export Button → /accounts/export-complete/?report_id=...&name=...
└── Back to Reports → /accounts/transparency-report/

report_detail.html (?id=...)
├── View Report details (voting/security/audit specific)
├── Download PDF Button → Triggers exportReport()
├── Print Button → window.print()
├── Go Back Button → window.history.back()
└── Back to Reports → /accounts/transparency-report/

export_complete.html (?report_id=...&name=...)
├── View Report Button → /accounts/report-detail/?id=...
├── Back to Reports Button → /accounts/transparency-report/
└── Auto-redirect (5s) → /accounts/transparency-report/
```

---

## 🔧 Implementation Details

### Parameter Passing

All navigation uses URL query parameters:

```
// Filter page
/accounts/filtered-reports/?type=voting
/accounts/filtered-reports/?type=security
/accounts/filtered-reports/?type=audit

// Report detail
/accounts/report-detail/?id=vote_001
/accounts/report-detail/?id=sec_002
/accounts/report-detail/?id=audit_001

// Export complete
/accounts/export-complete/?report_id=vote_001&name=January%202026%20Election%20Results
```

### URL Retrieval in JavaScript

```javascript
// Get report ID from URL
getReportIdFromUrl() {
    const params = new URLSearchParams(window.location.search);
    return params.get('id') || 'unknown';
}

// Get filter type from URL
getFilterTypeFromUrl() {
    const params = new URLSearchParams(window.location.search);
    return params.get('type') || 'all';
}

// Get report name from URL
getReportNameFromUrl() {
    const params = new URLSearchParams(window.location.search);
    return decodeURIComponent(params.get('name') || 'Report');
}
```

### Timing Delays

- **Filter navigation:** 500ms delay (allows UI feedback)
- **View navigation:** 300ms delay (notification display)
- **Export navigation:** 1000ms delay (file download start)
- **Auto-redirect on export complete:** 5 seconds countdown

---

## 📱 Sample Reports

The system includes 6 sample reports:

### Voting Reports
1. **vote_001** - January 2026 Election Results
   - 2,450 votes, 8 candidates, 87.5% turnout
2. **vote_002** - December 2025 Election Results
   - 2,180 votes, 6 candidates, 82.3% turnout

### Security Reports
1. **sec_001** - System Security Audit
   - 0 vulnerabilities, 100% compliance
2. **sec_002** - Q4 Security Review
   - 1 vulnerability, 98% compliance

### Audit Reports
1. **audit_001** - Q1 2026 Compliance Report
   - 0 issues, verified
2. **audit_002** - Q4 2025 Audit Trail
   - 0 issues, verified

---

## 🎯 JavaScript Controllers

### TransparencyReportController
**File:** transparency_report.html

Controls the main dashboard with:
- `filterReports(filter, buttonElement)` - Filter and navigate
- `searchReports(term)` - Real-time search
- `viewReport(reportId)` - Navigate to detail page
- `exportReport(reportId)` - Download and navigate to complete page

### ReportDetailController
**File:** report_detail.html

Controls the detail page with:
- `getReportIdFromUrl()` - Extract ID from URL
- `loadReport()` - Load report data
- `renderReportDetail()` - Render content based on type
- `downloadReport()` - Download PDF
- `printReport()` - Print page

### FilteredReportsController
**File:** filtered_reports.html

Controls the filtered list with:
- `getFilterTypeFromUrl()` - Extract filter from URL
- `loadReports()` - Load and filter reports
- `renderReports()` - Render filtered list

### ExportCompletePage
**File:** export_complete.html

Controls the success page with:
- `getReportIdFromUrl()` - Extract report ID
- `getReportNameFromUrl()` - Extract report name
- `setupCountdown()` - 5-second countdown timer
- `logCompletion()` - Analytics logging

---

## 📋 URL Configuration

Add these URLs to your `urls.py`:

```python
from django.urls import path
from . import views

urlpatterns = [
    # Transparency reports
    path('transparency-report/', views.TransparencyReportView.as_view(), 
         name='transparency-report'),
    path('report-detail/', views.ReportDetailView.as_view(), 
         name='report-detail'),
    path('filtered-reports/', views.FilteredReportsView.as_view(), 
         name='filtered-reports'),
    path('export-complete/', views.ExportCompleteView.as_view(), 
         name='export-complete'),
    
    # API endpoints
    path('api/accounts/transparency/stats/', views.get_transparency_stats),
    path('api/accounts/transparency/reports/', views.get_transparency_reports),
    path('api/accounts/transparency/reports/<str:report_id>/', views.get_report_detail),
    path('api/accounts/transparency/audit-logs/', views.get_audit_logs),
    path('api/accounts/transparency/export-pdf/', views.export_report_pdf),
    path('api/accounts/transparency/analytics/', views.transparency_analytics_log),
]
```

---

## 🧪 Testing Checklist

### Filter Button Tests
- [ ] Click "All" → Shows 6 reports on refreshed page
- [ ] Click "Voting" → Navigates to filtered page with 2 voting reports
- [ ] Click "Security" → Navigates to filtered page with 2 security reports
- [ ] Click "Audit" → Navigates to filtered page with 2 audit reports
- [ ] Active button shows green highlighting
- [ ] Toast notifications appear with correct counts

### View Button Tests
- [ ] Click View on any report card → Navigates to detail page
- [ ] Detail page shows report name in title and breadcrumb
- [ ] Content displayed matches report type
- [ ] Back button returns to previous page
- [ ] "Back to Reports" button returns to main dashboard

### Export Button Tests
- [ ] Click Export → Shows loading notification
- [ ] PDF file downloads with correct filename
- [ ] Navigates to export complete page
- [ ] Report name displayed on success page
- [ ] 5-second countdown visible
- [ ] Auto-redirect to main dashboard after countdown

### Search Box Tests
- [ ] Type in search box → Reports filter in real-time
- [ ] Search "election" → Shows matching reports
- [ ] Search "security" → Shows security reports
- [ ] Clear search → Shows all reports
- [ ] Works with both name and type matching

### Navigation Tests
- [ ] Filtered page View buttons navigate to detail correctly
- [ ] Filtered page Export buttons navigate to complete page
- [ ] Detail page breadcrumbs navigate correctly
- [ ] Export complete page buttons work correctly
- [ ] Back buttons work with browser history

### Analytics Logging Tests
- [ ] Check browser console for logged events
- [ ] Verify SendBeacon requests in network tab
- [ ] All button clicks logged with correct data
- [ ] Page views logged on each navigation

---

## 🔒 Security Considerations

### CSRF Protection
All form submissions include CSRF token:
```javascript
getCsrfToken() {
    const token = document.querySelector('input[name="csrfmiddlewaretoken"]')?.value ||
                  document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='))?.split('=')[1];
    this.state.csrfToken = token || '';
}
```

### Safe Navigation
All onclick handlers include safety checks:
```javascript
onclick="transparencyReportController && transparencyReportController.method(); return false;"
```

### Data Validation
All parameters validated before use:
```javascript
if (!report) {
    this.showNotification('Report not found', 'error');
    return;
}
```

---

## 📊 Analytics Events

All button interactions logged:

```javascript
logUserInteraction(action, data = {})
// Examples:
// filter_applied: { filter: 'voting', results_count: 2 }
// report_viewed: { report_id, report_name, report_type }
// report_exported: { report_id, format: 'pdf' }
// report_export_failed: { report_id, status: 404 }
// export_complete_viewed: { report_id, report_name }
```

---

## 🚀 Deployment

1. Add URL configurations to `urls.py`
2. Create view classes in `views.py`
3. Deploy HTML templates to correct folder
4. Test all navigation flows
5. Verify analytics logging
6. Monitor for errors in production

---

## 📞 Support

For issues or questions about button navigation:
- Check browser console for errors
- Verify URL parameters are passed correctly
- Ensure Django views are properly configured
- Test with sample reports first

