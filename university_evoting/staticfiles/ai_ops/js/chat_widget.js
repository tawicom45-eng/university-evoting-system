(() => {
  const toggleBtn = document.getElementById('ai-help-toggle');
  if (!toggleBtn) return;
  const panel = document.getElementById('ai-help-panel');
  const msgBox = document.getElementById('ai-help-messages');
  const input = document.getElementById('ai-help-input');
  const sendBtn = document.getElementById('ai-help-send');
  const ticketBtn = document.getElementById('ai-help-ticket');
  let convo = null;
  const cfg = window.AI_HELP_CONFIG || {};
  const csrf = cfg.csrftoken || '';
  const headers = {'Content-Type':'application/json','X-CSRFToken':csrf};

  function addMessage(sender, text) {
    const div = document.createElement('div');
    div.className = `ai-msg ${sender}`;
    div.textContent = text;
    msgBox.appendChild(div);
    msgBox.scrollTop = msgBox.scrollHeight;
  }

  async function start() {
    const res = await fetch(cfg.startUrl, {method:'POST', headers});
    const data = await res.json();
    convo = data.conversation_id;
  }

  async function send() {
    if (!convo) await start();
    const text = (input.value || '').trim();
    if (!text) return;
    addMessage('user', text);
    input.value='';
    const url = cfg.messageUrl.replace('__CID__', convo);
    const res = await fetch(url, {method:'POST', headers, body: JSON.stringify({message:text})});
    const data = await res.json();
    if (data.reply) addMessage('ai', data.reply);
  }

  async function createTicket() {
    if (!convo) await start();
    const subject = "Assistance needed";
    const desc = Array.from(msgBox.querySelectorAll('.ai-msg')).map(m=>m.textContent).join(' | ');
    await fetch(cfg.ticketUrl, {method:'POST', headers, body: JSON.stringify({subject, description: desc})});
    addMessage('ai', 'Ticket created. Support will follow up.');
  }

  toggleBtn.onclick = () => { panel.classList.toggle('hidden'); if (!convo) start(); };
  document.getElementById('ai-help-close').onclick = () => panel.classList.add('hidden');
  sendBtn.onclick = send;
  ticketBtn.onclick = createTicket;
})();
