/* Ahmed Homegrown CRM presentation layer. Captured application assets remain unchanged. */
(() => {
  // This isolated local preview always uses a synthetic identity.
  try { localStorage.removeItem('pe-sign-out-pending'); } catch {}
  const syncTheme = () => {
    const theme = 'light';
    if (document.documentElement.dataset.theme !== theme) document.documentElement.dataset.theme = theme;
    document.documentElement.style.colorScheme = theme;
    try { localStorage.setItem('pe-theme', theme); } catch {}
  };
  syncTheme();
  new MutationObserver(syncTheme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  const refresh = () => {
    document.documentElement.dataset.ahmedPath = location.pathname.slice((window.AHMED_BASE || '').length) || '/';
    if (!document.querySelector('link[data-ahmed-icon]')) {
    document.querySelectorAll('link[rel*="icon"]').forEach(el => el.remove());
    const favicon = document.createElement('link');
    favicon.rel = 'icon'; favicon.type = 'image/svg+xml'; favicon.href = (window.AHMED_BASE || '') + '/ui/favicon.svg'; favicon.dataset.ahmedIcon = 'true';
    document.head.appendChild(favicon);
    }
    if (document.title !== 'Ahmed Homegrown CRM') document.title = 'Ahmed Homegrown CRM';
    const header = document.querySelector('header');
    const logo = header?.querySelector('[data-logo]');
    if (logo && !header.querySelector('.ahmed-brand')) {
      logo.hidden = true;
      const brand = document.createElement('a');
      brand.className = 'ahmed-brand';
      brand.href = (window.AHMED_BASE || '') + '/';
      brand.setAttribute('aria-label', 'Ahmed Homegrown CRM home');
      brand.innerHTML = '<span class="ahmed-monogram" aria-hidden="true">🌆</span><span class="ahmed-wordmark">Ahmed Homegrown CRM<small>Real estate workspace</small></span>';
      logo.parentElement.insertBefore(brand, logo);
      const oldName = logo.nextElementSibling;
      if (oldName && oldName !== brand) oldName.hidden = true;
    }
    document.querySelectorAll('button, [role="menuitem"]').forEach(button => {
      if (/^sign out$/i.test((button.getAttribute('aria-label') || button.textContent).trim())) button.hidden = true;
    });
    const banner = document.querySelector('[data-testid="demo-banner"]');
    if (banner && banner.textContent !== 'Frontend preview · No backend connected · Form entries aren’t saved') banner.textContent = 'Frontend preview · No backend connected · Form entries aren’t saved';
  };
  const start = () => {
    refresh();
    let scheduled = false;
    new MutationObserver(() => {
      if (scheduled) return;
      scheduled = true;
      requestAnimationFrame(() => { scheduled = false; refresh(); });
    }).observe(document.body, { childList: true, subtree: true });
  };
  document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', start) : start();
})();
