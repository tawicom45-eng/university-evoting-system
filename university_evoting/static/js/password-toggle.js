// Reusable password visibility toggle (vanilla JS)
// Adds a toggle button with Font Awesome icons to all password inputs on the page.
// Accessibility: button has aria-label and is keyboard operable (Enter/Space).

(function () {
  function createToggleFor(input) {
    if (!input || input.dataset.pwToggleApplied === '1') return;
    // Mark as applied
    input.dataset.pwToggleApplied = '1';

    // Create wrapper
    var wrapper = document.createElement('span');
    wrapper.className = 'pw-toggle-wrapper';

    // Insert wrapper before input and move input inside
    var parent = input.parentNode;
    parent.insertBefore(wrapper, input);
    wrapper.appendChild(input);

    // Create button
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'password-toggle-button';
    btn.setAttribute('aria-label', 'Show password');
    btn.setAttribute('title', 'Show password');
    btn.innerHTML = '<i class="fa fa-eye" aria-hidden="true"></i>';

    // Append button
    wrapper.appendChild(btn);

    // Toggle function
    function setShown(shown) {
      if (shown) {
        input.type = 'text';
        btn.innerHTML = '<i class="fa fa-eye-slash" aria-hidden="true"></i>';
        btn.setAttribute('aria-label', 'Hide password');
        btn.setAttribute('title', 'Hide password');
        btn.setAttribute('aria-pressed', 'true');
      } else {
        input.type = 'password';
        btn.innerHTML = '<i class="fa fa-eye" aria-hidden="true"></i>';
        btn.setAttribute('aria-label', 'Show password');
        btn.setAttribute('title', 'Show password');
        btn.setAttribute('aria-pressed', 'false');
      }
    }

    // Click handler
    btn.addEventListener('click', function (e) {
      e.preventDefault();
      setShown(input.type !== 'text');
      // Keep focus on the input after toggling for keyboard continuity
      try { input.focus(); } catch (err) {}
    });

    // Keyboard accessibility: Space or Enter toggles
    btn.addEventListener('keydown', function (e) {
      if (e.key === ' ' || e.key === 'Enter') {
        e.preventDefault();
        setShown(input.type !== 'text');
        try { input.focus(); } catch (err) {}
      }
    });
  }

  function init() {
    try {
      var inputs = Array.prototype.slice.call(document.querySelectorAll('input[type="password"]'));
      inputs.forEach(function (inp) {
        createToggleFor(inp);
      });
    } catch (err) {
      // silent failure
      console.error('password-toggle init error', err);
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
