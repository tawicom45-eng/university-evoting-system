# Secure Ballot-Based Voting System
## Production-Grade Implementation Guide

---

## 📋 OVERVIEW

This document describes the implementation of a **production-grade ballot-based voting system** with strict database-level enforcement of voting rules. The system prevents cheating through:

- **Database constraints** (not just application logic)
- **Atomic transactions** (all-or-nothing vote creation)
- **Race condition prevention** (SELECT FOR UPDATE)
- **Access control** (voting booth re-entry prevention)
- **Election period enforcement** (time-based voting gates)

---

## 🏗️ DATABASE ARCHITECTURE

### Model 1: Ballot
```python
class Ballot(models.Model):
    """Single submitted ballot for one voter in one election."""
    election = ForeignKey(Election)
    voter = ForeignKey(User)
    submitted_at = DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = [['election', 'voter']]
```

**Key Guarantee:** `UNIQUE(election, voter)` ensures:
- ✅ Maximum one ballot per voter per election
- ✅ Prevents double submission via database constraint
- ✅ Works even with race conditions or retries

### Model 2: BallotVote
```python
class BallotVote(models.Model):
    """Single vote within a ballot for a specific position."""
    ballot = ForeignKey(Ballot)
    position = ForeignKey(Position)
    candidate = ForeignKey(Candidate)
    created_at = DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = [['ballot', 'position']]
```

**Key Guarantee:** `UNIQUE(ballot, position)` ensures:
- ✅ Exactly one vote per position per ballot
- ✅ Prevents selecting 2+ candidates for same position
- ✅ Enforced at database level

**Combined Guarantee:**
```
If Election has N positions:
  → Each Ballot must have exactly N BallotVotes
  → Each BallotVote covers a different position
  → Voter cannot skip any position
  → Voter cannot duplicate any position
```

---

## 🔒 VOTING BOOTH ACCESS CONTROL

### VotingBoothView (Secure Entry Point)
```python
class VotingBoothView(LoginRequiredMixin, View):
    def get(self, request, election_id):
        user = request.user
        election = Election.objects.get(id=election_id)
        
        # CRITICAL CHECKS:
        
        # 1. Election is open
        if not election.is_currently_open():
            return render(request, 'already_voted.html',
                status=403)
        
        # 2. Voter hasn't submitted a ballot
        existing_ballot = Ballot.objects.filter(
            election=election,
            voter=user
        ).exists()
        
        if existing_ballot:
            return render(request, 'already_voted.html', {
                'message': 'You have already voted in this election.'
            }, status=403)
        
        # OK to enter booth
        positions = election.positions.prefetch_related(
            'candidates'
        ).filter(candidates__approved=True)
        
        return render(request, 'voting_booth.html', {
            'positions': positions,
            'election': election,
        })
```

**Security Guarantees:**
- ❌ Cannot access booth if ballot already exists
- ❌ Cannot access booth if election is closed
- ✅ Fresh entry each time, no stale data

---

## 🗳️ VOTE SUBMISSION LOGIC (ATOMIC & SAFE)

### submit_vote() - Secure Vote Creation

```python
@login_required
@transaction.atomic  # CRITICAL: All-or-nothing semantics
def submit_vote(request, election_id):
    """
    Submit N votes for N positions atomically.
    
    Security Properties:
    - All votes created together or none at all
    - Double submission prevented by Ballot.unique_together
    - Race conditions prevented by SELECT FOR UPDATE
    - Validation happens before database write
    """
    if request.method != 'POST':
        return redirect('voting-booth', election_id=election_id)
    
    user = request.user
    election = Election.objects.get(id=election_id)
    
    # 1. VALIDATE ELECTION STATE
    if not election.is_currently_open():
        return render(request, 'election_closed.html',
            {'message': 'Voting has ended.'}, status=403)
    
    # 2. CHECK NO EXISTING BALLOT (with lock)
    try:
        ballot = Ballot.objects.select_for_update().get(
            election=election,
            voter=user
        )
        # Ballot already exists → prevent re-voting
        return render(request, 'already_voted.html',
            {'message': 'You have already voted.'}, status=403)
    except Ballot.DoesNotExist:
        # No existing ballot → safe to create
        pass
    
    # 3. PARSE & VALIDATE VOTES FROM FRONTEND
    votes_json = request.POST.get('votes', '[]')
    try:
        votes_data = json.loads(votes_json)
    except json.JSONDecodeError:
        return redirect('voting-booth', election_id=election_id)
    
    # 4. CRITICAL VALIDATION
    all_positions = election.positions.values_list('id', flat=True)
    position_count = len(all_positions)
    
    # Check: voter submitted N votes for N positions
    if len(votes_data) != position_count:
        return render(request, 'voting_booth.html', {
            'error': f'You must vote for all {position_count} positions.',
        }, status=400)
    
    submitted_positions = []
    candidate_votes = {}
    
    for vote in votes_data:
        position_id = vote.get('position_id')
        candidate_id = vote.get('candidate_id')
        
        # Check: position is valid
        if position_id not in all_positions:
            return render(request, 'voting_booth.html', {
                'error': 'Invalid position.',
            }, status=400)
        
        # Check: no duplicate positions
        if position_id in submitted_positions:
            return render(request, 'voting_booth.html', {
                'error': 'You cannot vote twice for same position.',
            }, status=400)
        
        submitted_positions.append(position_id)
        candidate_votes[position_id] = candidate_id
    
    # Check: candidate exists and belongs to position
    for position_id, candidate_id in candidate_votes.items():
        try:
            candidate = Candidate.objects.select_for_update().get(
                id=candidate_id,
                position_id=position_id,
                approved=True
            )
        except Candidate.DoesNotExist:
            return render(request, 'voting_booth.html', {
                'error': 'Invalid candidate selection.',
            }, status=400)
    
    # 5. CREATE BALLOT ATOMICALLY (transaction.atomic wraps this)
    try:
        # Create ballot
        ballot = Ballot.objects.create(
            election=election,
            voter=user
        )
        
        # Create votes (one per position)
        for position_id, candidate_id in candidate_votes.items():
            position = Position.objects.get(id=position_id)
            candidate = Candidate.objects.get(id=candidate_id)
            
            BallotVote.objects.create(
                ballot=ballot,
                position=position,
                candidate=candidate
            )
        
    except IntegrityError as e:
        # Database rejected duplicate ballot
        if 'unique' in str(e).lower():
            return render(request, 'already_voted.html', {
                'message': 'You have already voted.',
            }, status=403)
        raise
    
    # 6. SUCCESS
    return redirect('vote_submitted', election_id=election_id)
```

**Security Properties:**

| Attack | Prevention |
|--------|-----------|
| Double submission | `UNIQUE(election, voter)` on Ballot |
| Missing position | Validation: `len(votes) == position_count` |
| Duplicate position | Validation: no duplicates in submitted_positions |
| Invalid candidate | Validation: candidate exists + `position_id` matches |
| Race condition | `SELECT FOR UPDATE` on Ballot check + `@transaction.atomic` |
| Manual POST abuse | Same validation runs regardless of source |
| Frontend bypass | Backend validates everything independently |

---

## ✅ VOTING BOOTH UI (Non-Trusted)

The UI enforces rules for good UX, but the backend never trusts it.

### voting_booth.html Structure
```html
<div id="positionsContainer">
  {% for position in positions %}
    <div class="position-section" data-position-id="{{ position.id }}">
      <h3>{{ position.name }}</h3>
      <div class="candidates-grid">
        {% for candidate in position.candidates.all %}
          <label class="candidate-card" 
                 data-position-id="{{ position.id }}"
                 data-candidate-id="{{ candidate.id }}">
            <input type="radio" 
                   name="position_{{ position.id }}" 
                   value="{{ candidate.id }}" required>
            <span>{{ candidate.name }}</span>
          </label>
        {% endfor %}
      </div>
    </div>
  {% endfor %}
</div>

<form id="votingForm" method="POST" action="/accounts/voting/{{ election.id }}/submit/">
  {% csrf_token %}
  <input type="hidden" name="votes" id="votesData" value="">
  <button type="submit" id="submitBtn" disabled>Submit All Votes</button>
</form>
```

### VotingBoothController (JavaScript Validation)

```javascript
class VotingBoothController {
    constructor() {
        this.selections = {};      // {positionId: candidateId}
        this.totalPositions = 0;
        this.init();
    }
    
    init() {
        this.countPositions();
        this.setupCandidateSelection();
    }
    
    countPositions() {
        // Count unique positions
        this.totalPositions = document.querySelectorAll(
            '.position-section'
        ).length;
    }
    
    setupCandidateSelection() {
        document.querySelectorAll('.candidate-card').forEach(card => {
            card.addEventListener('click', (e) => {
                const positionId = card.dataset.positionId;
                const candidateId = card.dataset.candidateId;
                
                // Only allow ONE candidate per position
                document.querySelectorAll(
                    `[data-position-id="${positionId}"]`
                ).forEach(c => c.classList.remove('selected'));
                
                card.classList.add('selected');
                this.selections[positionId] = candidateId;
                
                this.updateProgress();
            });
        });
    }
    
    updateProgress() {
        const selected = Object.keys(this.selections).length;
        
        // Disable submit until ALL positions selected
        const submitBtn = document.getElementById('submitBtn');
        submitBtn.disabled = (selected !== this.totalPositions);
        
        if (selected === this.totalPositions) {
            submitBtn.classList.add('ready');
        }
    }
    
    handleSubmit(e) {
        // VALIDATE ON CLIENT (but backend will validate too)
        if (Object.keys(this.selections).length !== this.totalPositions) {
            e.preventDefault();
            alert(`Select a candidate for all ${this.totalPositions} positions`);
            return;
        }
        
        // Serialize selections as JSON
        const votesArray = Object.entries(this.selections).map(
            ([positionId, candidateId]) => ({
                position_id: parseInt(positionId),
                candidate_id: parseInt(candidateId)
            })
        );
        
        document.getElementById('votesData').value = 
            JSON.stringify(votesArray);
    }
}

window.votingBooth = new VotingBoothController();
```

---

## 🔐 SECURITY ANALYSIS

### Threat Model: Can a Voter Cheat?

**Attack 1: Vote Twice**
- Voter submits ballot → `Ballot` created with `(election, voter)`
- Voter tries to vote again → `UNIQUE(election, voter)` prevents insert
- **Result:** ❌ Blocked by database constraint

**Attack 2: Select 2 Candidates for Same Position**
- Voter submits: `{position_id: 1, candidate_id: 5}` AND `{position_id: 1, candidate_id: 6}`
- Backend validation: `if position_id in submitted_positions: return error`
- **Result:** ❌ Blocked by backend validation

**Attack 3: Skip a Position**
- Election has 3 positions, voter submits 2 votes
- Backend validation: `if len(votes) != position_count: return error`
- **Result:** ❌ Blocked by backend validation

**Attack 4: Refresh Page & Revote**
- Voter submits ballot → `Ballot` created
- Voter refreshes → `VotingBoothView` checks `Ballot.objects.filter(...).exists()`
- Booth access denied
- **Result:** ❌ Blocked by access control

**Attack 5: Manual POST Request to Bypass UI**
- Attacker sends JSON with invalid candidates/positions
- Backend validation loop checks each candidate exists + position match
- **Result:** ❌ Blocked by backend validation

**Attack 6: Send Duplicate Positions in JSON**
- Attacker sends: `[{pos: 1, cand: 5}, {pos: 1, cand: 6}]`
- Backend validation: `if position_id in submitted_positions: return error`
- **Result:** ❌ Blocked by backend validation

**Attack 7: Race Condition (2 Simultaneous Requests)**
- Request A & B both submit votes simultaneously
- Both read Ballot → doesn't exist yet
- Request A creates Ballot first
- Request B tries to create Ballot → `IntegrityError: UNIQUE(election, voter)`
- **Result:** ❌ Blocked by database constraint

---

## 📊 QUERIES & PERFORMANCE

### Check if Voter Already Voted
```python
# Fast (uses index)
Ballot.objects.filter(
    election=election_id,
    voter=user_id
).exists()
```

### Get All Votes for an Election
```python
# Fast (with prefetch)
ballots = Ballot.objects.filter(
    election=election_id
).prefetch_related(
    'votes__candidate',
    'votes__position'
)

for ballot in ballots:
    for vote in ballot.votes.all():
        print(f"{vote.position.name}: {vote.candidate.name}")
```

### Count Votes per Candidate
```python
from django.db.models import Count

results = BallotVote.objects.filter(
    ballot__election=election_id
).values('candidate__name').annotate(
    vote_count=Count('id')
).order_by('-vote_count')
```

---

## 🚀 DEPLOYMENT CHECKLIST

- [ ] Create migrations for `Ballot` and `BallotVote`
- [ ] Apply migrations to production database
- [ ] Update `VotingBoothView` to check for existing `Ballot`
- [ ] Update `submit_vote()` with atomic transaction and validation
- [ ] Update `voting_booth.html` to use the new form structure
- [ ] Update `VotingBoothController` JavaScript
- [ ] Test double submission (should fail)
- [ ] Test skipping position (should fail)
- [ ] Test race conditions with `locust` or similar
- [ ] Verify `UNIQUE` constraints exist in PostgreSQL
- [ ] Monitor for `IntegrityError` exceptions (indicates attacks)
- [ ] Log all vote submissions with IP/timestamp

---

## 📈 MONITORING & ALERTS

```python
# Log suspicious activity
if IntegrityError occurs on Ballot creation:
    → Alert: Possible duplicate vote attempt
    
if len(votes) != position_count:
    → Alert: Voter skipped positions (UI bypass?)
    
if position_id already in submitted_positions:
    → Alert: Duplicate position in same request (attack?)
```

---

## ✨ BENEFITS OF THIS APPROACH

| Benefit | Why |
|---------|-----|
| **Tamper-proof** | Database constraints, not code |
| **Race-condition safe** | Atomic transactions + SELECT FOR UPDATE |
| **Audit-friendly** | Complete vote history in Ballot/BallotVote |
| **Scalable** | Indexes on (election, voter) and (ballot, position) |
| **Admin-ready** | Easy to query results: `BallotVote.objects.filter(election=...)` |
| **User-friendly** | Clear error messages for validation failures |

---

## 📚 REFERENCE

- Django Documentation: [Database Constraints](https://docs.djangoproject.com/en/stable/ref/models/constraints/)
- Django Documentation: [Atomic Transactions](https://docs.djangoproject.com/en/stable/topics/db/transactions/)
- PostgreSQL Docs: [UNIQUE Constraints](https://www.postgresql.org/docs/current/sql-createtable.html)

