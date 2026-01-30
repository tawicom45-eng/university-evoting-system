# University eVoting System - Template Inventory

## Overview
Complete set of responsive HTML templates for the university eVoting system, all using a consistent design system inspired by the login page.

## Directory Structure
```
templates/accounts/
├── base.html                    # Main layout template with header/footer
├── header.html                  # Navigation header partial
├── footer.html                  # Footer partial
│
├── Login & Authentication
├── login.html                   # Login page (existing)
├── register.html                # User registration (existing)
├── forget-password.html         # Password reset request (existing)
│
├── Voting Process Templates
├── voting_home.html             # Dashboard after login - shows active/upcoming elections
├── election_list.html           # List of all available elections with filtering
├── voting_booth.html            # Main voting interface with candidate selection
├── vote_confirmation.html       # Review page before final submission
├── vote_submitted.html          # Success page with receipt
├── already_voted.html           # Message if already voted in election
│
├── Information & Status
├── no_active_elections.html     # Empty state when no elections available
├── election_closed.html         # Message for completed/closed elections
├── voting_guidelines.html       # Comprehensive voting instructions & FAQ
├── privacy_policy.html          # Privacy information and data protection
│
├── Email Templates (email/)
├── email/vote_confirmation.html     # Confirmation email after voting
├── email/vote_receipt.html          # Detailed voting receipt email
├── email/login_credentials.html     # Initial account setup email
├── email/password_reset.html        # Password reset instructions
│
├── Error & Validation
├── 404.html                     # Page not found
├── 500.html                     # Server error
├── access_denied.html           # Unauthorized access attempt
├── session_expired.html         # Session timeout notification
│
├── Utility Templates
├── verify_identity.html         # Multi-factor authentication verification
├── terms_conditions.html        # Terms of service acceptance
└── maintenance.html             # System maintenance notification
```

## Design System

### Colors
- Primary Blue: #2c3e50
- Secondary Blue: #3498db
- Accent Gold: #f39c12
- Success Green: #27ae60
- Error Red: #e74c3c
- Light Gray: #ecf0f1
- Dark Gray: #7f8c8d

### Typography
- Font Family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif
- Headings: 24-36px, 700 weight
- Body: 14-16px, 400 weight

### Features
- Responsive design (mobile, tablet, desktop)
- Smooth animations and transitions
- Consistent styling across all pages
- Accessible forms with validation
- Security-focused messaging
- Professional gradient backgrounds
- Card-based layouts

## Template Categories

### 1. Main Layout (1 file)
- **base.html** - Provides consistent header, footer, and message display

### 2. Voting Process (6 files)
- **voting_home.html** - Dashboard showing eligible elections and voting status
- **election_list.html** - Filterable list of all elections with status indicators
- **voting_booth.html** - Main voting interface supporting single/multiple choice
- **vote_confirmation.html** - Final review before vote submission
- **vote_submitted.html** - Confirmation with receipt number and certificate
- **already_voted.html** - Message when voter has already participated

### 3. Information Pages (2 files)
- **voting_guidelines.html** - Complete voting guide with step-by-step instructions
- **privacy_policy.html** - Privacy protection and data handling information

### 4. Status Pages (2 files)
- **no_active_elections.html** - Empty state with guidance
- **election_closed.html** - Results availability notification

### 5. Email Templates (4 files in email/)
- **vote_confirmation.html** - Immediate confirmation after voting
- **vote_receipt.html** - Detailed receipt with vote summary
- **login_credentials.html** - Account setup with temporary password
- **password_reset.html** - Secure password reset link

### 6. Error Pages (4 files)
- **404.html** - Page not found
- **500.html** - Server error with support contact
- **access_denied.html** - Authorization failure
- **session_expired.html** - Session timeout with re-login option

### 7. Utility Pages (3 files)
- **verify_identity.html** - Multi-factor authentication
- **terms_conditions.html** - Legal acceptance
- **maintenance.html** - System maintenance notification

## Key Features by Template

### voting_home.html
- Welcome section with statistics
- Active elections grid with voting action
- Upcoming elections display
- Quick action cards
- Responsive stats dashboard

### election_list.html
- Advanced filtering (status, search)
- Election metadata display
- Voter status indicators
- Vote counts and turnout
- Results access links

### voting_booth.html
- Candidate cards with photos/info
- Single and multiple choice support
- Max selection limits
- Blank vote option
- Live countdown timer
- Progress indicator

### vote_confirmation.html
- Summary of selected votes
- Security information
- Compliance checkbox
- Final submission confirmation
- Cannot-be-changed warning

### vote_submitted.html
- Success animation
- Receipt number display
- Vote summary
- Security guarantees
- Print receipt option
- Next steps guidance

### voting_guidelines.html
- Table of contents
- Step-by-step voting process
- Security & privacy explanation
- Voter rights and responsibilities
- FAQ section with 7+ questions
- Contact support information

### privacy_policy.html
- Data collection details
- Vote anonymity explanation
- Security measures
- Data retention policy
- User rights section
- GDPR-style compliance info

## Email Templates

All email templates include:
- Professional header with gradient
- Clear messaging hierarchy
- Security information
- Action buttons
- Support contact info
- Responsive design

## Responsive Breakpoints

- Desktop: 1200px+
- Tablet: 768px - 1200px
- Mobile: Below 768px

## Accessibility Features

- Semantic HTML structure
- Proper heading hierarchy (h1-h4)
- ARIA labels where needed
- Keyboard navigation support
- Color contrast compliance
- Form field validation messages

## Context Variables Needed

### Base Template
- `user` - Current logged-in user
- `messages` - Django messages framework
- `now` - Current datetime

### Voting Templates
- `active_elections` - List of active elections
- `upcoming_elections` - List of upcoming elections
- `election` - Current election object
- `candidates` - List of candidates
- `selected_candidates` - User's vote selections
- `receipt_number` - Vote receipt
- `votes_cast` - Total votes by user

### Email Templates
- `voter_name` - Name of voter
- `election_title` - Election name
- `receipt_number` - Vote receipt
- `submission_time` - When vote was submitted
- `voting_url` - Link to voting system
- `reset_link` - Password reset link

## Integration Notes

1. Include in Django settings.py TEMPLATES configuration
2. Create corresponding URL patterns in urls.py
3. Create views for each template
4. Configure email backend for email templates
5. Set up static files for CSS/JavaScript
6. Configure authentication middleware
7. Set up CSRF protection
8. Configure session management

## Future Enhancements

- Dark mode support
- Multi-language support
- PDF receipt generation
- Email receipt attachment
- SMS notifications
- Real-time election updates
- Result visualization charts
- Accessibility audit implementation
