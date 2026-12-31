/**
 * Class Assignment Help — Shared Navigation & Progressive Enhancement
 * Follows a single semantic navigation tree: inline when the row fits,
 * native popover when narrow.
 */

(() => {
  'use strict';

  const header = document.getElementById('site-header');
  if (!header) return;

  const inner = header.querySelector('.header-inner');
  const menu = document.getElementById('site-menu');
  const menuButton = header.querySelector('.menu-button');

  if (!inner || !menu || !menuButton) return;

  const hasPopoverSupport = Object.hasOwn(HTMLElement.prototype, 'popover');

  // Lightweight fallback toggle if an older browser lacks the Popover API
  if (!hasPopoverSupport) {
    menuButton.addEventListener('click', () => {
      if (header.classList.contains('is-wide')) return;
      const isOpen = menu.classList.toggle(':popover-open');
      menuButton.setAttribute('aria-expanded', String(isOpen));
    });

    document.addEventListener('click', (event) => {
      if (header.classList.contains('is-wide')) return;
      if (!menu.classList.contains(':popover-open')) return;
      if (!menu.contains(event.target) && !menuButton.contains(event.target)) {
        menu.classList.remove(':popover-open');
        menuButton.setAttribute('aria-expanded', 'false');
      }
    });
  }

  let lastCollapsedWidth = 0;

  function syncMenuLayout(forceMeasure = false) {
    const isCurrentlyWide = header.classList.contains('is-wide');
    const currentWidth = header.clientWidth;

    // Avoid thrashing when shrinking while already collapsed
    if (!forceMeasure && !isCurrentlyWide && currentWidth <= lastCollapsedWidth) {
      return;
    }

    const wasPopoverOpen =
      hasPopoverSupport &&
      !isCurrentlyWide &&
      typeof menu.matches === 'function' &&
      menu.matches(':popover-open');

    header.classList.add('is-measuring');
    header.classList.add('is-wide');
    menu.removeAttribute('popover');

    const fitsInline = inner.scrollWidth <= inner.clientWidth;

    if (fitsInline) {
      menu.classList.remove(':popover-open');
      menuButton.setAttribute('aria-expanded', 'false');
      lastCollapsedWidth = 0;
    } else {
      header.classList.remove('is-wide');
      menu.setAttribute('popover', 'auto');
      lastCollapsedWidth = currentWidth;

      if (wasPopoverOpen && typeof menu.showPopover === 'function') {
        try {
          menu.showPopover();
        } catch {
          // Safe to ignore if browser blocks reopening during layout transition
        }
      }
    }

    requestAnimationFrame(() => {
      header.classList.remove('is-measuring');
    });
  }

  // Initial measurement + observers for resize/font load/dynamic text changes
  syncMenuLayout(true);

  if (document.fonts && document.fonts.ready) {
    document.fonts.ready.then(() => syncMenuLayout(true));
  }

  if (typeof ResizeObserver === 'function') {
    const observer = new ResizeObserver(() => syncMenuLayout(false));
    observer.observe(header);
    observer.observe(menu);
  } else {
    window.addEventListener('resize', () => syncMenuLayout(true), { passive: true });
  }

  // Keep subtle shadow/background transition when header is scrolled
  function updateScrolledState() {
    header.classList.toggle('is-scrolled', window.scrollY > 8);
  }
  updateScrolledState();
  window.addEventListener('scroll', updateScrolledState, { passive: true });
})();

/**
 * Auth forms & flash messages progressive enhancement:
 * - Show / Hide password toggles
 * - Dismissible flash messages
 * - Accessible aria-invalid / aria-describedby sync after interaction
 */
(() => {
  'use strict';

  // Dismissible flash messages
  document.addEventListener('click', (event) => {
    const dismissButton = event.target.closest('.flash-dismiss');
    if (!dismissButton) return;
    dismissButton.closest('.flash-message')?.remove();
  });

  // Show / Hide password toggles
  document.addEventListener('click', (event) => {
    const toggle = event.target.closest('[data-password-toggle]');
    if (!toggle) return;
    const input = document.getElementById(toggle.dataset.passwordToggle);
    if (!input) return;

    const revealing = input.type === 'password';
    input.type = revealing ? 'text' : 'password';
    toggle.setAttribute('aria-pressed', String(revealing));
    toggle.setAttribute('aria-label', revealing ? 'Hide password' : 'Show password');
    toggle.textContent = revealing ? 'Hide' : 'Show';
  });

  const forms = document.querySelectorAll('form[data-validate-form]');
  if (!forms.length) return;

  const supportsUserInvalid = CSS.supports('selector(:user-invalid)');
  const dirtyState = new WeakMap();
  const flagged = new WeakSet();
  const announced = new WeakSet();

  const linkError = (el, shown) => {
    const errorId = el.dataset.error;
    if (!errorId) return;
    const ids = (el.getAttribute('aria-describedby') || '')
      .split(/\s+/)
      .filter((id) => id && id !== errorId);
    if (shown) ids.push(errorId);
    if (ids.length) el.setAttribute('aria-describedby', ids.join(' '));
    else el.removeAttribute('aria-describedby');
  };

  // Single polite live region for post-blur validation feedback
  const announcer = document.createElement('div');
  announcer.setAttribute('aria-live', 'polite');
  announcer.classList.add('visually-hidden');
  document.body.append(announcer);
  let announceTimer;
  let announcedField;

  const spokenText = (node) => {
    const copy = node.cloneNode(true);
    copy.querySelectorAll('[aria-hidden="true"]').forEach((n) => n.remove());
    copy.querySelectorAll('[role="img"][aria-label]').forEach((n) => {
      n.replaceWith(`${n.getAttribute('aria-label')}: `);
    });
    return copy.textContent.replace(/\s+/g, ' ').trim();
  };

  const announceError = (el) => {
    const error = document.getElementById(el.dataset.error);
    if (!error) return;
    const label = el.labels?.[0] ? `${spokenText(el.labels[0])}: ` : '';
    clearTimeout(announceTimer);
    announcer.textContent = '';
    announcedField = el;
    announceTimer = setTimeout(() => {
      announcer.textContent = label + spokenText(error);
    }, 500);
  };

  const syncAria = (el, announce = false) => {
    if (!el.matches?.('input, select, textarea')) return;

    const invalid = supportsUserInvalid
      ? el.matches(':user-invalid')
      : el.classList.contains('user-invalid-fallback');

    if (invalid) {
      if (announce && !announced.has(el)) {
        announceError(el);
        announced.add(el);
      }
      el.setAttribute('aria-invalid', 'true');
      linkError(el, true);
      flagged.add(el);
    } else if (flagged.has(el) || el.getAttribute('aria-invalid') !== 'true') {
      el.setAttribute('aria-invalid', 'false');
      linkError(el, false);
      flagged.delete(el);
      announced.delete(el);
      if (announcedField === el) {
        clearTimeout(announceTimer);
        announcer.textContent = '';
      }
    }
  };

  forms.forEach((form) => {
    form.querySelectorAll('input, select, textarea').forEach((el) => {
      if (el.getAttribute('aria-invalid') !== 'true') {
        el.setAttribute('aria-invalid', 'false');
      }
    });

    form.addEventListener('input', (event) => {
      const el = event.target;
      el.classList?.remove('is-server-invalid');

      if (!supportsUserInvalid && el.checkValidity) {
        const state = dirtyState.get(el) || { hasInteracted: false, hasBlurred: false };
        state.hasInteracted = true;
        dirtyState.set(el, state);
        if (state.hasBlurred) {
          const isValid = el.validity.valid;
          el.classList.toggle('user-invalid-fallback', !isValid);
          el.classList.toggle('user-valid-fallback', isValid);
        }
      }

      if (el.hasAttribute?.('aria-invalid')) syncAria(el);
    });

    form.addEventListener(
      'blur',
      (event) => {
        const el = event.target;
        if (!supportsUserInvalid && el.checkValidity) {
          const state = dirtyState.get(el) || { hasInteracted: false, hasBlurred: false };
          state.hasBlurred = true;
          dirtyState.set(el, state);
          if (state.hasInteracted) {
            const isValid = el.validity.valid;
            el.classList.toggle('user-invalid-fallback', !isValid);
            el.classList.toggle('user-valid-fallback', isValid);
          }
        }
        syncAria(el, true);
      },
      true
    );

    form.addEventListener(
      'invalid',
      (event) => {
        const el = event.target;
        if (!supportsUserInvalid && el.checkValidity) {
          dirtyState.set(el, { hasInteracted: true, hasBlurred: true });
          el.classList.add('user-invalid-fallback');
          el.classList.remove('user-valid-fallback');
        }
        announced.add(el);
        syncAria(el);
      },
      true
    );
  });
})();

/**
 * Live estimate calculator on the Submit Assignment Request page.
 */
(() => {
  'use strict';

  const orderForm = document.getElementById('order-form');
  if (!orderForm) return;

  const serviceSelect = document.getElementById('id_service_type');
  const levelSelect = document.getElementById('id_academic_level');
  const pagesInput = document.getElementById('id_pages');

  const outService = document.getElementById('estimate-service');
  const outLevel = document.getElementById('estimate-level');
  const outRate = document.getElementById('estimate-rate');
  const outPages = document.getElementById('estimate-pages');
  const outTotal = document.getElementById('estimate-total-value');

  if (!serviceSelect || !levelSelect || !pagesInput || !outTotal) return;

  const rates = {
    'High School & Foundation': 12,
    Undergraduate: 16,
    'Graduate & Capstone': 22,
  };

  function updateEstimate() {
    const level = levelSelect.value;
    const rate = rates[level] ?? 16;
    const rawPages = parseInt(pagesInput.value, 10);
    const pages = Number.isFinite(rawPages) && rawPages >= 1 ? Math.min(rawPages, 200) : 1;
    const total = rate * pages;

    if (outService) outService.textContent = serviceSelect.value;
    if (outLevel) outLevel.textContent = level;
    if (outRate) outRate.textContent = `$${rate.toFixed(2)}`;
    if (outPages) outPages.textContent = String(pages);
    outTotal.textContent = `$${total.toFixed(2)}`;
  }

  serviceSelect.addEventListener('change', updateEstimate);
  levelSelect.addEventListener('change', updateEstimate);
  pagesInput.addEventListener('input', updateEstimate);
  updateEstimate();
})();
