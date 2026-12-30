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
