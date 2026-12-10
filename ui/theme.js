/* Ahmed CRM presentation layer. Captured application assets remain unchanged. */
(() => {
  const media = window.matchMedia('(prefers-color-scheme: dark)');
  const syncTheme = () => {
    const theme = media.matches ? 'dark' : 'light';
    if (document.documentElement.dataset.theme !== theme) document.documentElement.dataset.theme = theme;
    document.documentElement.style.colorScheme = theme;
    try { localStorage.setItem('pe-theme', theme); } catch {}
  };
  syncTheme();
  media.addEventListener('change', syncTheme);
  new MutationObserver(syncTheme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
  const refresh = () => {
    document.documentElement.dataset.ahmedPath = location.pathname;
    if (document.title !== 'Ahmed CRM') document.title = 'Ahmed CRM';
    const header = document.querySelector('header');
    const logo = header?.querySelector('[data-logo]');
    if (logo && !header.querySelector('.ahmed-brand')) {
      logo.hidden = true;
      const brand = document.createElement('a');
      brand.className = 'ahmed-brand';
      brand.href = '/';
      brand.setAttribute('aria-label', 'Ahmed CRM home');
      brand.innerHTML = '<span class="ahmed-monogram" aria-hidden="true">a.</span><span class="ahmed-wordmark">Ahmed CRM<small>Real estate workspace</small></span>';
      logo.parentElement.insertBefore(brand, logo);
      const oldName = logo.nextElementSibling;
      if (oldName && oldName !== brand) oldName.hidden = true;
    }
    const banner = document.querySelector('[data-testid="demo-banner"]');
    if (banner && banner.textContent !== 'Preview workspace · Sample data · Read only') banner.textContent = 'Preview workspace · Sample data · Read only';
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
