// Global page initializer for account templates
(function(){
  function safeJSON(obj){ try{ return JSON.parse(obj); }catch(e){ return null; } }

  function initCommon(){
    // copy-to-clipboard buttons: data-copy-target -> selector
    document.querySelectorAll('[data-copy-target]').forEach(btn=>{
      btn.addEventListener('click', e=>{
        const sel = btn.getAttribute('data-copy-target');
        const el = document.querySelector(sel);
        if(!el) return;
        const text = el.innerText || el.value || '';
        navigator.clipboard?.writeText(text).then(()=>{
          btn.classList.add('copied');
          setTimeout(()=>btn.classList.remove('copied'),1200);
        }).catch(()=>{});
      });
    });

    // delegated ajax links: data-ajax-url and data-ajax-target
    document.body.addEventListener('click', function(e){
      const a = e.target.closest('[data-ajax-url]');
      if(!a) return;
      e.preventDefault();
      const url = a.getAttribute('data-ajax-url');
      const target = a.getAttribute('data-ajax-target');
      if(!url || !target) return;
      const container = document.querySelector(target);
      if(!container) return;
      if(window.AccountsAPI && AccountsAPI.fetchHTML){
        AccountsAPI.fetchHTML(url).then(html=>{ container.innerHTML = html; });
      } else {
        fetch(url, {credentials:'same-origin'}).then(r=>r.text()).then(html=>container.innerHTML = html).catch(()=>{});
      }
    });
  }

  function initVotingHome(){
    // open candidate modal
    document.querySelectorAll('[data-open-candidates]').forEach(btn=>{
      btn.addEventListener('click', ()=>{
        const id = btn.getAttribute('data-open-candidates') || '#candidateModal';
        const modal = document.querySelector(id);
        if(modal) modal.classList.toggle('open');
      });
    });

    // vote button confirmation
    document.querySelectorAll('.vote-button').forEach(b=>{
      b.addEventListener('click', e=>{
        e.preventDefault();
        const url = b.getAttribute('data-vote-url') || b.href;
        if(!url) return;
        if(!confirm('Confirm your vote?')) return;
        if(window.AccountsAPI && AccountsAPI.fetchJSON){
          AccountsAPI.fetchJSON(url, {method:'POST'}).then(resp=>{ if(resp && resp.redirect) window.location = resp.redirect; else location.reload(); }).catch(()=>location.reload());
        } else {
          fetch(url, {method:'POST', credentials:'same-origin', headers:{'X-CSRFToken': (window.AccountsAPI && AccountsAPI.getCSRFToken)?AccountsAPI.getCSRFToken() : ''}}).then(r=>r.json()).then(j=>{ if(j.redirect) window.location=j.redirect; else location.reload(); }).catch(()=>location.reload());
        }
      });
    });
  }

  function initBallotPreview(){
    const printBtn = document.querySelector('[data-print-ballot]');
    if(printBtn) printBtn.addEventListener('click', ()=>window.print());
  }

  function initCandidateProfile(){
    document.querySelectorAll('[data-endorse-url]').forEach(btn=>{
      btn.addEventListener('click', e=>{
        e.preventDefault();
        const url = btn.getAttribute('data-endorse-url');
        if(!url) return;
        if(window.AccountsAPI && AccountsAPI.fetchJSON){
          AccountsAPI.fetchJSON(url, {method:'POST'}).then(()=>btn.setAttribute('disabled','true')).catch(()=>{});
        } else {
          fetch(url, {method:'POST', credentials:'same-origin', headers:{'X-CSRFToken': (window.AccountsAPI && AccountsAPI.getCSRFToken)?AccountsAPI.getCSRFToken() : ''}}).then(()=>btn.setAttribute('disabled','true')).catch(()=>{});
        }
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function(){
    try{ initCommon(); }catch(e){}
    try{
      // best-effort detection by id or data-page attribute
      if(document.getElementById('voting-home') || document.body.getAttribute('data-page')==='voting_home') initVotingHome();
      if(document.getElementById('ballot-preview') || document.body.getAttribute('data-page')==='ballot_preview') initBallotPreview();
      if(document.querySelector('.candidate-profile') || document.body.getAttribute('data-page')==='candidate_profile') initCandidateProfile();
    }catch(e){}
  });

})();
