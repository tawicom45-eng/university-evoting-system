// UI helpers: dark mode toggle and small utilities
(function(){
  function setTheme(theme){
    if(theme === 'dark') document.documentElement.setAttribute('data-theme','dark');
    else document.documentElement.removeAttribute('data-theme');
    try{ localStorage.setItem('evote-theme', theme); }catch(e){}
  }
  document.addEventListener('DOMContentLoaded', function(){
    const saved = (localStorage.getItem('evote-theme')||'').toString();
    if(saved === 'dark') setTheme('dark');
    // add a small toggle in the navbar
    const nav = document.querySelector('.navbar .container-fluid');
    if(nav){
      const btn = document.createElement('button');
      btn.className = 'btn btn-sm btn-outline-secondary ms-2';
      btn.type = 'button';
      btn.textContent = saved === 'dark' ? 'Light' : 'Dark';
      btn.addEventListener('click', function(){
        const cur = document.documentElement.hasAttribute('data-theme') ? 'dark' : 'light';
        const next = cur === 'dark' ? 'light' : 'dark';
        setTheme(next);
        btn.textContent = next === 'dark' ? 'Light' : 'Dark';
      });
      const userLinks = document.querySelector('.navbar .ms-auto');
      if(userLinks) userLinks.appendChild(btn);
    }
  });
})();
