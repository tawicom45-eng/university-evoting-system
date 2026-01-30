import os
from datetime import datetime

OUT_DIR = "evote-ui"
ASSETS_NOTE = """Assets expected:
- assets/img/campus.jpg
- assets/img/logo.svg
(You can replace these paths with your own.)
"""

# -----------------------------
# Shared design: same vibe as your Login/Register (modern glass UI, blue/gold, animations)
# -----------------------------
BASE_CSS = r"""
:root{
  --bg:#071225;
  --blue:#0b4aa2;
  --blue2:#083a7b;
  --gold:#f6c343;
  --text:#0f172a;
  --muted:rgba(15,23,42,.72);
  --white:#fff;

  --glass: rgba(255,255,255,.12);
  --glass2: rgba(255,255,255,.18);
  --card: rgba(255,255,255,.92);

  --line: rgba(255,255,255,.22);
  --line2: rgba(15,23,42,.10);

  --shadow: 0 18px 60px rgba(0,0,0,.35);
  --shadow2: 0 12px 30px rgba(0,0,0,.22);

  --r: 22px;
  --r2: 18px;
  --container: 1180px;
}

*{box-sizing:border-box}
html,body{height:100%}
body{
  margin:0;
  font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Arial;
  color: var(--text);
  background: var(--bg);
  overflow-x:hidden;
}

/* Background */
.bg{
  position:fixed; inset:0; z-index:-3;
  background:
    radial-gradient(1200px 600px at 18% 12%, rgba(246,195,67,.18), transparent 55%),
    radial-gradient(1100px 650px at 88% 28%, rgba(11,74,162,.34), transparent 55%),
    linear-gradient(90deg, rgba(7,18,37,.88), rgba(7,18,37,.45)),
    url("assets/img/campus.jpg");
  background-size: cover;
  background-position: center;
  filter: saturate(1.05);
}
.bg::after{
  content:"";
  position:absolute; inset:0;
  background: linear-gradient(180deg, rgba(7,18,37,.62), rgba(7,18,37,.90));
  z-index:-2;
}

/* Blobs */
.blob{
  position:fixed;
  width: 420px; height: 420px;
  border-radius: 50%;
  filter: blur(24px);
  opacity: .55;
  z-index:-1;
  animation: floaty 12s ease-in-out infinite;
}
.blob.b1{
  left:-170px; top:80px;
  background: radial-gradient(circle at 30% 30%, rgba(246,195,67,.85), rgba(246,195,67,.05));
  animation-duration: 14s;
}
.blob.b2{
  right:-180px; top:10px;
  background: radial-gradient(circle at 30% 30%, rgba(11,74,162,.92), rgba(11,74,162,.05));
  animation-duration: 16s;
}
.blob.b3{
  left:28%; bottom:-260px;
  width: 560px; height: 560px;
  background: radial-gradient(circle at 30% 30%, rgba(99,102,241,.72), rgba(99,102,241,.05));
  animation-duration: 18s;
}
@keyframes floaty{
  0%,100%{ transform: translate3d(0,0,0) scale(1); }
  50%{ transform: translate3d(0,-18px,0) scale(1.03); }
}

/* Layout */
.container{
  width:min(var(--container), calc(100% - 32px));
  margin-inline:auto;
}
.header{
  position:sticky; top:0; z-index:20;
  backdrop-filter: blur(12px);
  background: linear-gradient(180deg, rgba(7,18,37,.82), rgba(7,18,37,.55));
  border-bottom: 1px solid rgba(255,255,255,.10);
}
.nav{
  display:flex; align-items:center; justify-content:space-between;
  padding: 14px 0; gap: 12px;
}
.brand{
  display:flex; align-items:center; gap:10px;
  text-decoration:none; color: var(--white);
  font-weight: 900; letter-spacing:.4px;
}
.brand img{
  width: 36px; height:36px; object-fit:contain;
  filter: drop-shadow(0 10px 18px rgba(0,0,0,.30));
}
.brand span{font-size:14px; opacity:.95}

.navlinks{display:flex; align-items:center; gap:10px; flex-wrap:wrap}
.navlinks a{
  text-decoration:none;
  color: rgba(255,255,255,.90);
  font-weight: 900;
  font-size: 13px;
  padding:10px 12px;
  border-radius: 12px;
  transition: background .15s ease, transform .15s ease;
}
.navlinks a:hover{ background: rgba(255,255,255,.10); transform: translateY(-1px); }

.main{ padding: 22px 0 44px; }

/* UI components */
.card{
  background: rgba(255,255,255,.92);
  border: 1px solid rgba(255,255,255,.55);
  border-radius: var(--r);
  box-shadow: var(--shadow);
  overflow:hidden;
}
.pad{ padding: 18px; }
.panelTitle{
  display:flex; align-items:center; justify-content:space-between;
  padding: 16px 18px;
  border-bottom: 1px solid rgba(15,23,42,.10);
  background: rgba(255,255,255,.92);
}
.panelTitle h2, .panelTitle h3{
  margin:0;
  font-size: 15px;
  letter-spacing:-.2px;
}
.panelTitle .sub{
  font-weight: 900;
  color: rgba(15,23,42,.62);
  font-size: 12px;
  margin-top: 2px;
}

.h1{
  margin:0 0 6px;
  letter-spacing:-.6px;
  font-size: clamp(20px, 2.6vw, 34px);
  line-height:1.05;
}
.p{
  margin:0;
  color: rgba(15,23,42,.70);
  font-weight: 850;
  line-height:1.55;
  max-width: 80ch;
}

.grid2{
  display:grid;
  grid-template-columns: 1fr .95fr;
  gap: 14px;
  align-items:start;
  animation: fadeUp .75s ease both;
}
.grid3{
  display:grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
  animation: fadeUp .75s ease both;
}
@keyframes fadeUp{
  from{ opacity:0; transform: translateY(10px); }
  to{ opacity:1; transform: translateY(0); }
}

.btn{
  display:inline-flex; align-items:center; justify-content:center; gap:10px;
  padding: 12px 14px; border-radius: 16px;
  border: 1px solid transparent; cursor:pointer;
  font-weight: 950; letter-spacing: .2px;
  user-select:none;
  transition: transform .12s ease, box-shadow .12s ease, background .12s ease, opacity .12s ease;
  text-decoration:none;
  white-space:nowrap;
}
.btn:active{ transform: translateY(1px); }
.btnBlue{
  background: linear-gradient(180deg, var(--blue), var(--blue2));
  color: #fff;
  box-shadow: 0 16px 30px rgba(11,74,162,.30);
}
.btnBlue:hover{ box-shadow: 0 18px 36px rgba(11,74,162,.40); }
.btnGold{
  background: linear-gradient(180deg, var(--gold), #eab308);
  color:#1a1a1a;
  box-shadow: 0 16px 30px rgba(246,195,67,.22);
}
.btnGold:hover{ box-shadow: 0 18px 36px rgba(246,195,67,.34); }
.btnGhost{
  background: rgba(255,255,255,.10);
  color: rgba(255,255,255,.92);
  border: 1px solid rgba(255,255,255,.16);
}
.btnGhost:hover{ background: rgba(255,255,255,.14); }
.btn[disabled]{ opacity:.65; cursor:not-allowed; }

/* Forms */
.field{ display:grid; gap:6px; margin-top:12px; }
label{ font-weight: 950; font-size: 12px; color: rgba(15,23,42,.82); letter-spacing:.2px; }
.control{
  display:flex; align-items:center; gap:10px;
  background: rgba(255,255,255,.92);
  border: 1px solid rgba(15,23,42,.14);
  border-radius: 16px;
  padding: 12px 12px;
  transition: box-shadow .15s ease, border-color .15s ease, transform .15s ease;
}
.control:focus-within{
  border-color: rgba(11,74,162,.55);
  box-shadow: 0 0 0 4px rgba(11,74,162,.15);
  transform: translateY(-1px);
}
.icon{
  width: 34px; height: 34px; border-radius: 12px;
  display:grid; place-items:center;
  background: rgba(11,74,162,.10);
  color: rgba(11,74,162,.95);
  font-weight: 950;
  user-select:none;
}
input, select, textarea{
  width: 100%;
  border: 0;
  outline: none;
  background: transparent;
  font: inherit;
  font-weight: 850;
  color: rgba(15,23,42,.90);
}
textarea{ min-height: 110px; resize: vertical; }

/* Tables */
.tableWrap{ padding: 12px 18px 18px; }
table{
  width:100%;
  border-collapse:separate;
  border-spacing:0 10px;
  font-weight: 850;
  color: rgba(15,23,42,.82);
}
th{
  text-align:left;
  font-size: 12px;
  color: rgba(15,23,42,.55);
  padding: 6px 10px;
  font-weight: 950;
  letter-spacing:.2px;
}
td{
  padding: 12px 10px;
  background: rgba(15,23,42,.04);
  border: 1px solid rgba(15,23,42,.08);
  border-left: 0;
  border-right: 0;
}
tr td:first-child{
  border-left: 1px solid rgba(15,23,42,.08);
  border-top-left-radius: 16px;
  border-bottom-left-radius: 16px;
}
tr td:last-child{
  border-right: 1px solid rgba(15,23,42,.08);
  border-top-right-radius: 16px;
  border-bottom-right-radius: 16px;
}

/* Toast */
.toast{
  position: fixed;
  left: 50%;
  bottom: 22px;
  transform: translateX(-50%) translateY(20px);
  opacity: 0;
  pointer-events:none;
  background: rgba(255,255,255,.92);
  border: 1px solid rgba(15,23,42,.10);
  border-radius: 16px;
  padding: 12px 14px;
  box-shadow: var(--shadow2);
  display:flex; align-items:center; gap:10px;
  min-width: min(680px, calc(100% - 24px));
  transition: opacity .25s ease, transform .25s ease;
  z-index: 1100;
}
.toast.show{ opacity: 1; transform: translateX(-50%) translateY(0); }
.toast .ticon{
  width: 34px; height:34px;
  border-radius: 14px;
  display:grid; place-items:center;
  font-weight: 950;
  background: rgba(11,74,162,.12);
  color: rgba(11,74,162,.95);
}
.toast .ttext{ display:grid; gap:2px; font-weight: 900; color: rgba(15,23,42,.88); }
.toast .ttext small{ font-weight: 850; color: rgba(15,23,42,.66); }

/* Responsive */
@media (max-width: 980px){
  .grid2{ grid-template-columns: 1fr; }
  .grid3{ grid-template-columns: 1fr; }
}
@media (max-width: 560px){
  .navlinks{ display:none; }
  .btn{ width:100%; }
}
"""

BASE_JS = r"""
// Toast helper (shared)
const toast = document.getElementById("toast");
const toastIcon = document.getElementById("toastIcon");
const toastTitle = document.getElementById("toastTitle");
const toastMsg = document.getElementById("toastMsg");
let toastTimer = null;

function showToast(type, title, msg){
  if(!toast) return;
  const map = {
    info:   {icon:"i", bg:"rgba(11,74,162,.12)", fg:"rgba(11,74,162,.95)"},
    success:{icon:"✓", bg:"rgba(34,197,94,.14)", fg:"rgba(22,163,74,.95)"},
    warn:   {icon:"!", bg:"rgba(245,158,11,.16)", fg:"rgba(180,83,9,.95)"},
    error:  {icon:"×", bg:"rgba(239,68,68,.14)", fg:"rgba(220,38,38,.95)"}
  };
  const t = map[type] || map.info;

  toastIcon.textContent = t.icon;
  toastIcon.style.background = t.bg;
  toastIcon.style.color = t.fg;
  toastTitle.textContent = title;
  toastMsg.textContent = msg;

  toast.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("show"), 3200);
}
"""

def page_shell(title: str, nav_html: str, body_html: str, page_js: str = "") -> str:
    year = datetime.now().year
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>{title} | University E-Voting System</title>
  <meta name="description" content="{title} page for University E-Voting System." />
  <style>
{BASE_CSS}
  </style>
</head>
<body>
  <div class="bg" aria-hidden="true"></div>
  <div class="blob b1" aria-hidden="true"></div>
  <div class="blob b2" aria-hidden="true"></div>
  <div class="blob b3" aria-hidden="true"></div>

  <header class="header">
    <div class="container nav">
      <a class="brand" href="index.html">
        <img src="assets/img/logo.svg" alt="University logo" />
        <span>UNIVERSITY E-VOTING SYSTEM</span>
      </a>
      <nav class="navlinks">
        {nav_html}
      </nav>
    </div>
  </header>

  <main class="main">
    <div class="container">
      {body_html}
    </div>
  </main>

  <div class="toast" id="toast" role="status" aria-live="polite">
    <div class="ticon" id="toastIcon">i</div>
    <div class="ttext">
      <div id="toastTitle">Notice</div>
      <small id="toastMsg">Message here</small>
    </div>
  </div>

  <script>
{BASE_JS}
{page_js}
  </script>

  <footer style="padding: 0 0 28px;">
    <div class="container" style="color: rgba(255,255,255,.78); font-weight:900; font-size:12px; text-align:center;">
      © {year} University E-Voting System • UI Prototype
    </div>
  </footer>
</body>
</html>
"""

def simple_form_page(h1, desc, fields):
    # fields: list of tuples (label, icon, type, placeholder)
    inputs = []
    for (lab, ic, typ, ph) in fields:
        tag = "textarea" if typ == "textarea" else "input"
        extra = 'rows="4"' if typ == "textarea" else f'type="{typ}"'
        inputs.append(f"""
        <div class="field">
          <label>{lab}</label>
          <div class="control">
            <div class="icon">{ic}</div>
            <{tag} {extra} placeholder="{ph}"></{tag}>
          </div>
        </div>
        """)
    return f"""
    <section class="card">
      <div class="pad">
        <h1 class="h1">{h1}</h1>
        <p class="p">{desc}</p>
        <div class="grid2" style="margin-top:14px;">
          <div class="card"><div class="pad">
            <h3 style="margin:0;font-size:15px;letter-spacing:-.2px;">Form</h3>
            {''.join(inputs)}
            <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap;">
              <button class="btn btnBlue" onclick="showToast('success','Submitted','Connect to backend/API.')">Submit</button>
              <button class="btn btnGold" onclick="showToast('info','Saved','Draft saved (demo).')">Save Draft</button>
            </div>
          </div></div>

          <div class="card"><div class="pad">
            <h3 style="margin:0;font-size:15px;letter-spacing:-.2px;">Tips</h3>
            <p class="p" style="max-width:none;margin-top:10px;">
              This page is styled with the same modern glass UI. In your backend, add validation,
              CSRF protection, and proper session handling.
            </p>
            <div style="margin-top:12px;display:grid;gap:10px;">
              <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;"><div class="pad">
                <b>✅ Responsive</b><div style="color:rgba(15,23,42,.7);font-weight:850;margin-top:6px;">Mobile-first layout included.</div>
              </div></div>
              <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;"><div class="pad">
                <b>🛡️ Secure UX</b><div style="color:rgba(15,23,42,.7);font-weight:850;margin-top:6px;">Add 2FA + rate limit + audit logs.</div>
              </div></div>
            </div>
          </div></div>
        </div>
      </div>
    </section>
    """

def dashboard_page(title, subtitle, actions):
    action_buttons = " ".join([f'<a class="btn {cls}" href="{href}">{txt}</a>' for txt, href, cls in actions])
    return f"""
    <section class="card">
      <div class="pad">
        <h1 class="h1">{title}</h1>
        <p class="p">{subtitle}</p>
        <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap;">
          {action_buttons}
          <button class="btn btnGhost" onclick="showToast('info','Refresh','Fetch latest data from backend (demo).')">🔄 Refresh</button>
        </div>

        <div class="grid3" style="margin-top:14px;">
          <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;"><div class="pad">
            <div style="font-weight:950;color:rgba(15,23,42,.65);font-size:12px;">Active Elections</div>
            <div style="font-weight:950;font-size:22px;margin-top:8px;">1</div>
          </div></div>
          <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;"><div class="pad">
            <div style="font-weight:950;color:rgba(15,23,42,.65);font-size:12px;">Notifications</div>
            <div style="font-weight:950;font-size:22px;margin-top:8px;">3</div>
          </div></div>
          <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;"><div class="pad">
            <div style="font-weight:950;color:rgba(15,23,42,.65);font-size:12px;">Security Status</div>
            <div style="font-weight:950;font-size:22px;margin-top:8px;">OK</div>
          </div></div>
        </div>

        <div class="grid2" style="margin-top:14px;">
          <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;">
            <div class="panelTitle">
              <div>
                <h3>Updates</h3>
                <div class="sub">Announcements & reminders</div>
              </div>
              <button class="btn btnGhost" onclick="showToast('success','Marked','All updates marked as read.')">✓ Mark read</button>
            </div>
            <div class="pad" style="display:grid;gap:10px;">
              <div style="padding:12px;border-radius:18px;background:rgba(15,23,42,.04);border:1px solid rgba(15,23,42,.08);font-weight:900;">
                📣 Voting is open <div style="font-weight:850;color:rgba(15,23,42,.7);margin-top:6px;">Cast your vote before deadline.</div>
              </div>
              <div style="padding:12px;border-radius:18px;background:rgba(15,23,42,.04);border:1px solid rgba(15,23,42,.08);font-weight:900;">
                🛡️ Security checks enabled <div style="font-weight:850;color:rgba(15,23,42,.7);margin-top:6px;">Duplicate vote prevention active.</div>
              </div>
            </div>
          </div>

          <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;">
            <div class="panelTitle">
              <div>
                <h3>Quick Table</h3>
                <div class="sub">Recent activity</div>
              </div>
              <button class="btn btnGold" onclick="showToast('info','Export','Export CSV/PDF from backend.')">⬇️ Export</button>
            </div>
            <div class="tableWrap">
              <table>
                <thead>
                  <tr><th>Item</th><th>Status</th><th>Time</th></tr>
                </thead>
                <tbody>
                  <tr><td>Election Setup</td><td>Completed</td><td>10:20</td></tr>
                  <tr><td>Voter Sync</td><td>Running</td><td>10:33</td></tr>
                  <tr><td>Audit Export</td><td>Pending</td><td>10:40</td></tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

      </div>
    </section>
    """

# -----------------------------
# Define the 75 pages (filename -> title + content type)
# Some pages have rich “advanced” content, others are strong templates ready to connect to backend.
# -----------------------------
PAGES = [
  # Public
  ("index.html","Landing","landing"),
  ("about.html","About","simple"),
  ("how-it-works.html","How It Works","simple"),
  ("rules.html","Election Rules","simple"),
  ("faq.html","FAQ","simple"),
  ("contact.html","Contact","form_contact"),
  ("public-results.html","Public Results","table"),
  ("verify-account.html","Verify Account","form_verify"),
  ("announcements.html","Announcements","table"),

  # Auth
  ("login.html","Login","form_login"),
  ("register.html","Register","form_register"),
  ("forgot-password.html","Forgot Password","form_forgot"),
  ("reset-password.html","Reset Password","form_reset"),
  ("two-factor.html","Two-Factor Verification","form_2fa"),
  ("session-expired.html","Session Expired","simple"),
  ("access-denied.html","Access Denied","simple"),

  # Voter
  ("voter-dashboard.html","Voter Dashboard","dashboard_voter"),
  ("elections.html","Elections","table"),
  ("election-detail.html","Election Detail","simple"),
  ("vote.html","Vote","vote_rich"),
  ("confirm-vote.html","Confirm Vote","simple"),
  ("vote-success.html","Vote Success","simple"),
  ("ballot-receipt.html","Ballot Receipt","table"),
  ("candidates.html","Candidates","table"),
  ("candidate-profile.html","Candidate Profile","simple"),
  ("voting-history.html","Voting History","table"),
  ("notifications.html","Notifications","table"),
  ("my-profile.html","My Profile","form_profile"),
  ("settings.html","Settings","form_settings"),
  ("change-password.html","Change Password","form_change_pw"),
  ("complaints.html","Complaints / Appeals","form_complaints"),
  ("helpdesk.html","Helpdesk Tickets","table"),

  # Candidate
  ("candidate-dashboard.html","Candidate Dashboard","dashboard_candidate"),
  ("candidate-profile-edit.html","Edit Candidate Profile","form_candidate_edit"),
  ("candidate-campaign.html","Campaign","form_campaign"),
  ("candidate-posters.html","Poster Generator","simple"),
  ("candidate-statistics.html","Candidate Statistics","table"),
  ("candidate-messages.html","Candidate Messages","table"),

  # Admin
  ("admin-login.html","Admin Login","form_admin_login"),
  ("admin-dashboard.html","Admin Dashboard","dashboard_admin"),
  ("admin-elections.html","Manage Elections","table"),
  ("admin-election-detail.html","Election Config","form_election_config"),
  ("admin-positions.html","Manage Positions","table"),
  ("admin-candidates.html","Manage Candidates","table"),
  ("admin-voters.html","Manage Voters","table"),
  ("admin-results.html","Results Management","table"),
  ("admin-audit-logs.html","Audit Logs","table"),
  ("admin-reports.html","Reports","table"),
  ("admin-notifications.html","Admin Notifications","table"),
  ("admin-settings.html","Admin Settings","form_settings"),
  ("admin-backup.html","Backup & Restore","simple"),
  ("admin-security.html","Security Controls","table"),

  # Registrar
  ("registrar-dashboard.html","Registrar Dashboard","dashboard_registrar"),
  ("registrar-voters.html","Verify Students","table"),
  ("registrar-eligibility.html","Eligibility Rules","form_eligibility"),
  ("registrar-reports.html","Registrar Reports","table"),

  # Security
  ("security-dashboard.html","Security Dashboard","dashboard_security"),
  ("ip-monitoring.html","IP Monitoring","table"),
  ("fraud-detection.html","Fraud Detection","table"),
  ("lockout-management.html","Lockout Management","table"),

  # Analytics
  ("results-live.html","Live Results","table"),
  ("results-final.html","Final Results","table"),
  ("charts.html","Charts & Analytics","simple"),
  ("export-results.html","Export Results","simple"),

  # Utility
  ("maintenance.html","Maintenance","simple"),
  ("error-404.html","404 Not Found","simple"),
  ("error-500.html","500 Server Error","simple"),
  ("privacy-policy.html","Privacy Policy","simple"),
  ("terms.html","Terms & Conditions","simple"),
  ("logs.html","System Logs","table"),

  # Advanced optional
  ("blockchain-verification.html","Blockchain Verification","simple"),
  ("qr-verification.html","QR Verification","simple"),
  ("observer-dashboard.html","Observer Dashboard","dashboard_observer"),
  ("api-status.html","API Status","table"),
  ("integration-settings.html","Integration Settings","form_settings"),
]

# -----------------------------
# Page builders (content)
# -----------------------------
def nav_default():
    return """
<a href="index.html">Home</a>
<a href="login.html">Login</a>
<a href="register.html">Register</a>
<a href="voter-dashboard.html">Voter</a>
<a href="admin-dashboard.html">Admin</a>
"""

def build_landing():
    return f"""
<section class="card">
  <div class="pad">
    <h1 class="h1">University E-Voting System</h1>
    <p class="p">Secure, modern and transparent elections for students. Built with a clean glass UI, responsive layout, animations, and advanced UX patterns.</p>
    <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap;">
      <a class="btn btnBlue" href="login.html">Login</a>
      <a class="btn btnGold" href="register.html">Create Account</a>
      <a class="btn btnGhost" href="how-it-works.html">How it works</a>
      <a class="btn btnGhost" href="public-results.html">Public results</a>
    </div>

    <div class="grid3" style="margin-top:14px;">
      <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;"><div class="pad"><b>🛡️ Secure</b><div style="color:rgba(15,23,42,.7);font-weight:850;margin-top:6px;">2FA, audit logs, rate limits.</div></div></div>
      <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;"><div class="pad"><b>⚡ Fast</b><div style="color:rgba(15,23,42,.7);font-weight:850;margin-top:6px;">Simple flow: Verify → Vote → Receipt.</div></div></div>
      <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;"><div class="pad"><b>📊 Transparent</b><div style="color:rgba(15,23,42,.7);font-weight:850;margin-top:6px;">Results + exports + observer views.</div></div></div>
    </div>
  </div>
</section>
"""

def build_table_page(title):
    return f"""
<section class="card">
  <div class="panelTitle">
    <div>
      <h2>{title}</h2>
      <div class="sub">Advanced table layout with filtering controls (connect to backend)</div>
    </div>
    <div style="display:flex;gap:10px;flex-wrap:wrap;">
      <button class="btn btnGhost" onclick="showToast('info','Filter','Add real filtering via JS/API.')">🔎 Filter</button>
      <button class="btn btnGold" onclick="showToast('info','Export','Export from backend as CSV/PDF.')">⬇️ Export</button>
    </div>
  </div>
  <div class="tableWrap">
    <table>
      <thead>
        <tr><th>Name</th><th>Status</th><th>Updated</th></tr>
      </thead>
      <tbody>
        <tr><td>Sample item A</td><td>Active</td><td>Today</td></tr>
        <tr><td>Sample item B</td><td>Pending</td><td>Yesterday</td></tr>
        <tr><td>Sample item C</td><td>Closed</td><td>Last week</td></tr>
      </tbody>
    </table>
  </div>
</section>
"""

def build_simple_page(title):
    return f"""
<section class="card">
  <div class="pad">
    <h1 class="h1">{title}</h1>
    <p class="p">
      This is a modern page template using the same design system (glass UI, responsive layout, animations).
      Connect it to your backend to load real content dynamically.
    </p>
    <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap;">
      <button class="btn btnBlue" onclick="showToast('success','Action','Connect this action to your backend.')">Primary Action</button>
      <button class="btn btnGold" onclick="showToast('info','Secondary','Optional secondary action.')">Secondary</button>
    </div>
  </div>
</section>
"""

def build_vote_page():
    # Lightweight but advanced vote UI (positions + candidates + confirm modal + submit animation)
    return """
<section class="card">
  <div class="pad">
    <h1 class="h1">Vote</h1>
    <p class="p">Select candidates per position, review and submit. (Prototype UI — connect to backend to lock ballot.)</p>

    <div class="grid2" style="margin-top:14px;">
      <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;">
        <div class="panelTitle">
          <div><h3>Positions</h3><div class="sub">Pick one per position</div></div>
          <span class="sub" id="progress">0 / 4</span>
        </div>
        <div class="pad" id="posList" style="display:grid;gap:10px;"></div>
      </div>

      <div class="card" style="box-shadow:var(--shadow2);border-radius:18px;">
        <div class="panelTitle">
          <div><h3 id="candTitle">Candidates</h3><div class="sub" id="candSub">Choose a position</div></div>
          <button class="btn btnBlue" id="reviewBtn" disabled>Review & Submit</button>
        </div>
        <div class="pad" id="candGrid" style="display:grid;grid-template-columns:repeat(2,1fr);gap:12px;"></div>
      </div>
    </div>
  </div>
</section>

<!-- Modal -->
<div id="modal" style="position:fixed;inset:0;display:none;place-items:center;background:rgba(0,0,0,.45);backdrop-filter:blur(10px);z-index:999;padding:18px;">
  <div class="card" style="width:min(760px,100%);border-radius:22px;">
    <div class="panelTitle">
      <div><h3>Confirm Vote</h3><div class="sub">Your ballot will be locked after submission</div></div>
      <button class="btn btnGhost" id="closeModal">✕</button>
    </div>
    <div class="pad" id="reviewList" style="display:grid;gap:10px;"></div>
    <div class="pad" style="display:flex;gap:10px;flex-wrap:wrap;">
      <button class="btn btnGhost" id="cancelSubmit">Cancel</button>
      <button class="btn btnBlue" id="submitVote">Submit Vote</button>
    </div>
  </div>
</div>

<!-- Submit overlay -->
<div id="overlay" style="position:fixed;inset:0;display:none;place-items:center;background:rgba(0,0,0,.45);backdrop-filter:blur(10px);z-index:1000;padding:18px;">
  <div class="card" style="width:min(520px,100%);border-radius:22px;">
    <div class="pad" style="text-align:center;">
      <div id="spinner" style="width:78px;height:78px;border-radius:50%;border:6px solid rgba(11,74,162,.18);border-top-color:rgba(11,74,162,.95);margin:8px auto 12px;animation:spin 1s linear infinite;"></div>
      <div id="done" style="display:none;width:78px;height:78px;border-radius:50%;margin:8px auto 12px;display:grid;place-items:center;background:rgba(34,197,94,.14);border:1px solid rgba(34,197,94,.18);color:rgba(22,163,74,.95);font-size:34px;font-weight:950;">✓</div>
      <div style="font-weight:950;font-size:18px;letter-spacing:-.2px;" id="overlayTitle">Submitting...</div>
      <div style="color:rgba(15,23,42,.72);font-weight:850;line-height:1.55;margin-top:6px;" id="overlayMsg">Verifying and recording your vote.</div>
      <div id="receiptBox" style="display:none;margin-top:14px;">
        <div style="font-weight:950;color:rgba(15,23,42,.80);">Receipt ID</div>
        <div style="margin-top:6px;font-weight:950;font-size:16px;" id="receipt">—</div>
        <div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap;justify-content:center;">
          <a class="btn btnGold" href="voter-dashboard.html">Go to Dashboard</a>
        </div>
      </div>
    </div>
  </div>
</div>

<style>
@keyframes spin{ to{ transform: rotate(360deg); } }
@media (max-width:980px){ #candGrid{ grid-template-columns: 1fr !important; } }
</style>
"""

VOTE_JS = r"""
const data = {
  positions: ["President","Vice President","Secretary","Treasurer"],
  candidates: {
    "President": [
      {id:"P1", name:"Amina K.", dept:"Computing", text:"Better Wi-Fi, student support, transparency."},
      {id:"P2", name:"Brian T.", dept:"Business", text:"Clubs funding, open forums, faster support."},
    ],
    "Vice President": [
      {id:"VP1", name:"David R.", dept:"Arts", text:"Inclusive representation & welfare."},
      {id:"VP2", name:"Esther N.", dept:"Health", text:"Mental health & better hostels."},
    ],
    "Secretary": [
      {id:"S1", name:"Faith W.", dept:"Computing", text:"Clear minutes & weekly updates."},
      {id:"S2", name:"George O.", dept:"Business", text:"Documentation + feedback channel."},
    ],
    "Treasurer": [
      {id:"T1", name:"Hassan A.", dept:"Engineering", text:"Public budget summaries & accountability."},
      {id:"T2", name:"Ivy L.", dept:"Education", text:"Fair allocations and audited records."},
    ]
  }
};
let active = data.positions[0];
const selections = {};

const posList = document.getElementById("posList");
const candGrid = document.getElementById("candGrid");
const candTitle = document.getElementById("candTitle");
const candSub = document.getElementById("candSub");
const progress = document.getElementById("progress");
const reviewBtn = document.getElementById("reviewBtn");

function render(){
  // positions
  posList.innerHTML = "";
  data.positions.forEach(p=>{
    const chosen = selections[p];
    const el = document.createElement("div");
    el.style.padding="12px";
    el.style.borderRadius="18px";
    el.style.background = (p===active) ? "rgba(11,74,162,.10)" : "rgba(15,23,42,.04)";
    el.style.border = (p===active) ? "1px solid rgba(11,74,162,.20)" : "1px solid rgba(15,23,42,.08)";
    el.style.cursor="pointer";
    el.style.fontWeight="950";
    el.innerHTML = `${p}<div style="font-weight:850;color:rgba(15,23,42,.7);margin-top:6px;">${chosen?("Selected: "+chosen.name):"Not selected"}</div>`;
    el.onclick = ()=>{ active = p; render(); };
    posList.appendChild(el);
  });

  // candidates
  const list = data.candidates[active] || [];
  candTitle.textContent = "Candidates — " + active;
  candSub.textContent = "Select exactly one candidate";
  candGrid.innerHTML = "";
  list.forEach((c,idx)=>{
    const isSel = selections[active]?.id === c.id;
    const card = document.createElement("div");
    card.style.padding="12px";
    card.style.borderRadius="20px";
    card.style.background = isSel ? "rgba(11,74,162,.08)" : "rgba(15,23,42,.04)";
    card.style.border = isSel ? "1px solid rgba(11,74,162,.35)" : "1px solid rgba(15,23,42,.08)";
    card.style.cursor="pointer";
    card.style.transition="transform .18s ease";
    card.onmouseenter=()=>card.style.transform="translateY(-2px)";
    card.onmouseleave=()=>card.style.transform="translateY(0)";
    card.innerHTML = `
      <div style="font-weight:950;">${c.name}</div>
      <div style="font-weight:850;color:rgba(15,23,42,.7);margin-top:4px;">${c.dept}</div>
      <div style="font-weight:850;color:rgba(15,23,42,.75);margin-top:10px;line-height:1.45;">${c.text}</div>
      ${isSel?'<div style="margin-top:10px;font-weight:950;color:rgba(22,163,74,.95)">✓ Selected</div>':""}
    `;
    card.onclick=()=>{
      selections[active]=c;
      // auto move next unselected
      const next = data.positions.find(x=>!selections[x]);
      if(next) active = next;
      render();
    };
    candGrid.appendChild(card);
    // stagger
    card.style.opacity="0";
    card.style.transform="translateY(8px)";
    setTimeout(()=>{
      card.style.transition="opacity .25s ease, transform .25s ease";
      card.style.opacity="1";
      card.style.transform="translateY(0)";
    }, 30 + idx*50);
  });

  // progress
  const total = data.positions.length;
  const chosenCount = Object.keys(selections).filter(k=>selections[k]).length;
  progress.textContent = `${chosenCount} / ${total}`;
  const ready = chosenCount === total;
  reviewBtn.disabled = !ready;
}
render();

// Modal / Submit
const modal = document.getElementById("modal");
const overlay = document.getElementById("overlay");
const reviewList = document.getElementById("reviewList");
const closeModal = document.getElementById("closeModal");
const cancelSubmit = document.getElementById("cancelSubmit");
const submitVote = document.getElementById("submitVote");
const overlayTitle = document.getElementById("overlayTitle");
const overlayMsg = document.getElementById("overlayMsg");
const spinner = document.getElementById("spinner");
const done = document.getElementById("done");
const receiptBox = document.getElementById("receiptBox");
const receiptEl = document.getElementById("receipt");

reviewBtn.onclick = ()=>{
  reviewList.innerHTML = "";
  data.positions.forEach(p=>{
    const row = document.createElement("div");
    row.style.padding="12px";
    row.style.borderRadius="18px";
    row.style.background="rgba(15,23,42,.04)";
    row.style.border="1px solid rgba(15,23,42,.08)";
    row.style.display="flex";
    row.style.justifyContent="space-between";
    row.style.gap="12px";
    row.style.fontWeight="950";
    row.innerHTML = `<div>${p}</div><div style="color:rgba(15,23,42,.75)">${selections[p].name}</div>`;
    reviewList.appendChild(row);
  });
  modal.style.display="grid";
};
closeModal.onclick = ()=> modal.style.display="none";
cancelSubmit.onclick = ()=> modal.style.display="none";

function makeReceipt(){
  const t = Date.now().toString(36).toUpperCase();
  const r = Math.random().toString(36).slice(2,6).toUpperCase();
  return `EV-${new Date().getFullYear()}-${t}-${r}`;
}

submitVote.onclick = ()=>{
  modal.style.display="none";
  overlay.style.display="grid";
  spinner.style.display="block";
  done.style.display="none";
  receiptBox.style.display="none";
  overlayTitle.textContent="Submitting...";
  overlayMsg.textContent="Verifying and recording your vote.";
  setTimeout(()=>{
    spinner.style.display="none";
    done.style.display="grid";
    overlayTitle.textContent="Vote Submitted!";
    overlayMsg.textContent="Ballot locked. Receipt generated.";
    const receipt = makeReceipt();
    receiptEl.textContent = receipt;
    receiptBox.style.display="block";
    localStorage.setItem("evote_receipt", receipt);
    showToast("success","Vote recorded","Receipt stored for dashboard demo.");
  }, 1200);
};
"""

def build_page(filename, title, kind):
    nav = nav_default()

    if kind == "landing":
        body = build_landing()
        js = "/* landing-specific JS can go here */"

    elif kind.startswith("dashboard"):
        if kind == "dashboard_voter":
            body = dashboard_page("Voter Dashboard", "Stats, updates and a fast path to voting.", [
                ("🗳️ Vote Now","vote.html","btnBlue"),
                ("📌 Elections","elections.html","btnGold"),
            ])
            js = "/* voter dashboard JS */\n" + r"""
const r = localStorage.getItem("evote_receipt");
if(r){ showToast("success","Receipt found","Last vote receipt: " + r); }
"""
        elif kind == "dashboard_admin":
            body = dashboard_page("Admin Dashboard", "Manage elections, candidates, voters, results and audit logs.", [
                ("🗂️ Elections","admin-elections.html","btnBlue"),
                ("🧾 Audit Logs","admin-audit-logs.html","btnGold"),
            ])
            js = "/* admin dashboard JS */"
        elif kind == "dashboard_candidate":
            body = dashboard_page("Candidate Dashboard", "Update campaign profile, posters, and messages.", [
                ("📝 Edit Profile","candidate-profile-edit.html","btnBlue"),
                ("🖼️ Posters","candidate-posters.html","btnGold"),
            ])
            js = "/* candidate dashboard JS */"
        elif kind == "dashboard_registrar":
            body = dashboard_page("Registrar Dashboard", "Verify students and manage eligibility rules.", [
                ("✅ Verify Students","registrar-voters.html","btnBlue"),
                ("📜 Eligibility Rules","registrar-eligibility.html","btnGold"),
            ])
            js = "/* registrar dashboard JS */"
        elif kind == "dashboard_security":
            body = dashboard_page("Security Dashboard", "Monitor suspicious activity, lockouts, and IP monitoring.", [
                ("🌐 IP Monitoring","ip-monitoring.html","btnBlue"),
                ("🕵️ Fraud Detection","fraud-detection.html","btnGold"),
            ])
            js = "/* security dashboard JS */"
        elif kind == "dashboard_observer":
            body = dashboard_page("Observer Dashboard", "Independent observer view (read-only): results, logs, exports.", [
                ("📊 Live Results","results-live.html","btnBlue"),
                ("🧾 Audit Logs","admin-audit-logs.html","btnGold"),
            ])
            js = "/* observer dashboard JS */"
        else:
            body = dashboard_page(title, "Dashboard template.", [("Home","index.html","btnBlue")])
            js = ""

    elif kind == "vote_rich":
        body = build_vote_page()
        js = VOTE_JS

    elif kind == "table":
        body = build_table_page(title)
        js = ""

    elif kind.startswith("form_"):
        if kind == "form_contact":
            body = simple_form_page("Contact Support","Send a message to support (connect to backend ticket system).",[
                ("Full Name","🧑","text","Your name"),
                ("Email","📧","email","you@example.com"),
                ("Message","💬","textarea","Describe your issue"),
            ])
            js = ""
        elif kind == "form_login":
            body = simple_form_page("Login","Login UI template. Connect to backend authentication.",[
                ("Student ID / Email","👤","text","e.g. BCSC/2023/0123"),
                ("Password","🔒","password","Enter password"),
            ])
            js = ""
        elif kind == "form_register":
            body = simple_form_page("Register","Create voter account. Connect to backend registration & verification.",[
                ("Full Name","🧑","text","Your full name"),
                ("Student ID","🪪","text","BCSC/2023/0123"),
                ("Email","📧","email","you@example.com"),
                ("Department","🏫","text","Computing & Informatics"),
                ("Password","🔒","password","Strong password"),
            ])
            js = ""
        else:
            body = simple_form_page(title,"Modern advanced form template.",[
                ("Field 1","🧾","text","Enter value"),
                ("Field 2","⚙️","text","Enter value"),
            ])
            js = ""
    else:
        body = build_simple_page(title)
        js = ""

    return page_shell(title, nav, body, js)

def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for (fname, title, kind) in PAGES:
        html = build_page(fname, title, kind)
        with open(os.path.join(OUT_DIR, fname), "w", encoding="utf-8") as f:
            f.write(html)

    readme = os.path.join(OUT_DIR, "README.txt")
    with open(readme, "w", encoding="utf-8") as f:
        f.write("University E-Voting UI (Single-file pages)\n\n")
        f.write(ASSETS_NOTE + "\n")
        f.write("Open index.html in a browser.\n")

    print(f"Done. Generated {len(PAGES)} pages in: {OUT_DIR}/")

if __name__ == "__main__":
    main()
