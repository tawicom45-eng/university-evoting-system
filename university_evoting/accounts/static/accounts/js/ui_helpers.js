(() => {
  // Inject minimal styles for toasts and a fullscreen spinner overlay
  const styleId = "ui-helpers-styles";
  if (!document.getElementById(styleId)) {
    const style = document.createElement("style");
    style.id = styleId;
    style.textContent = `
      .toast-container{position:fixed;top:18px;right:18px;z-index:2000;display:flex;flex-direction:column;gap:10px;max-width:360px}
      .toast{min-width:220px;padding:10px 12px;border-radius:10px;color:#0f172a;background:#e2e8f0;box-shadow:0 6px 16px rgba(0,0,0,0.08);display:flex;align-items:center;gap:10px;opacity:.98;font-weight:600;font-size:13px}
      .toast.success{background:#dcfce7;color:#166534}
      .toast.error{background:#fee2e2;color:#991b1b}
      .toast.info{background:#e0f2fe;color:#0ea5e9}
      .toast.warning{background:#fef3c7;color:#92400e}
      .toast .close{margin-left:auto;cursor:pointer;font-weight:700}
      .spinner-overlay{position:fixed;inset:0;display:flex;align-items:center;justify-content:center;background:rgba(15,23,42,0.45);backdrop-filter:blur(2px);z-index:1900;opacity:0;pointer-events:none;transition:opacity .18s ease}
      .spinner-overlay.active{opacity:1;pointer-events:auto}
      .spinner-card{background:#fff;padding:16px 22px;border-radius:14px;box-shadow:0 10px 40px rgba(0,0,0,0.12);display:flex;align-items:center;gap:12px;font-weight:700;color:#0f172a}
      .spinner-dot{width:12px;height:12px;border-radius:50%;background:#10b981;animation:pulse .9s ease-in-out infinite}
      .spinner-dot:nth-child(2){animation-delay:.12s}
      .spinner-dot:nth-child(3){animation-delay:.24s}
      @keyframes pulse{0%,100%{transform:scale(.75);opacity:.55}50%{transform:scale(1.15);opacity:1}}
    `;
    document.head.appendChild(style);
  }

  const ensureToastContainer = () => {
    let el = document.querySelector(".toast-container");
    if (!el) {
      el = document.createElement("div");
      el.className = "toast-container";
      el.setAttribute("role", "status");
      el.setAttribute("aria-live", "polite");
      document.body.appendChild(el);
    }
    return el;
  };

  const showToast = (message, type = "info", opts = {}) => {
    const container = ensureToastContainer();
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    const close = document.createElement("span");
    close.className = "close";
    close.textContent = "×";
    close.onclick = () => toast.remove();
    toast.append(document.createTextNode(message), close);
    container.appendChild(toast);
    const ttl = opts.ttl ?? 3200;
    setTimeout(() => toast.remove(), ttl);
  };

  const ensureSpinner = () => {
    let overlay = document.querySelector(".spinner-overlay");
    if (!overlay) {
      overlay = document.createElement("div");
      overlay.className = "spinner-overlay";
      const card = document.createElement("div");
      card.className = "spinner-card";
      const dotsWrapper = document.createElement("div");
      dotsWrapper.style.display = "flex";
      dotsWrapper.style.gap = "6px";
      [1, 2, 3].forEach(() => {
        const d = document.createElement("div");
        d.className = "spinner-dot";
        dotsWrapper.appendChild(d);
      });
      const label = document.createElement("span");
      label.className = "spinner-label";
      label.textContent = "Loading...";
      card.append(dotsWrapper, label);
      overlay.appendChild(card);
      document.body.appendChild(overlay);
    }
    return overlay;
  };

  const showSpinner = (label = "Loading...") => {
    const overlay = ensureSpinner();
    const labelEl = overlay.querySelector(".spinner-label");
    if (labelEl) labelEl.textContent = label;
    overlay.classList.add("active");
  };

  const hideSpinner = () => {
    const overlay = ensureSpinner();
    overlay.classList.remove("active");
  };

  window.showToast = showToast;
  window.showSpinner = showSpinner;
  window.hideSpinner = hideSpinner;
})();
