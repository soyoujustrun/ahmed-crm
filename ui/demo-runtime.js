/* Static frontend preview: synthetic responses only, never a connected backend. */
(() => {
  const base = window.AHMED_BASE || '';
  const originalFetch = window.fetch.bind(window);
  const notice = () => {
    let element = document.getElementById('preview-action-notice');
    if (!element) {
      element = document.createElement('div');
      element.id = 'preview-action-notice';
      element.setAttribute('role', 'status');
      element.style.cssText = 'position:fixed;bottom:80px;left:50%;transform:translateX(-50%);z-index:100001;padding:14px 20px;border-radius:10px;background:#17171c;color:white;font:14px/1.5 system-ui;max-width:90vw;box-shadow:0 4px 20px #0002';
      document.body.appendChild(element);
    }
    element.textContent = 'Frontend preview — no backend is connected, so form entries aren’t saved.';
    clearTimeout(window.ahmedNoticeTimer);
    window.ahmedNoticeTimer = setTimeout(() => element.remove(), 5000);
  };
  const json = (body, status = 200) => new Response(JSON.stringify(body), {status, headers:{'Content-Type':'application/json'}});
  const missing = path => json({error:'not_found', message:'No record is available in this frontend preview.', path},404);
  window.fetch = async (input, options = {}) => {
    const url = new URL(typeof input === 'string' || input instanceof URL ? input : input.url, location.href);
    const method = (options.method || input.method || 'GET').toUpperCase();
    if (url.origin !== location.origin) return json({error:'preview_external_service_disabled'},403);
    const path = url.pathname.startsWith(base + '/api/') ? url.pathname.slice(base.length) : url.pathname;
    if (path.startsWith('/api/')) {
      if (path === '/api/ai/models') return json({models:[],source:'preview'});
      if (method !== 'GET' && method !== 'HEAD') {
        if (path !== '/api/client-errors') notice();
        return json({error:'local_read_only',message:'Frontend preview: no backend is connected and form entries are not saved.'},405);
      }
      if (Object.hasOwn(window.AHMED_FIXTURES, path)) return json(window.AHMED_FIXTURES[path]);
      if (/^\/api\/assistant\/conversations\/[^/]+\/messages$/.test(path)) return json({messages:[],actions:[],nextCursor:null});
      if (/^\/api\/finance\/reconcile\/[^/]+\/lines$/.test(path)) return json({rows:[],items:[],lines:[],nextCursor:null});
      return missing(path);
    }
    if (/\/(?:sign-in|sign-out|two-factor)(?:\/|$)/.test(path)) return json({error:'preview_auth_disabled'},405);
    if (method !== 'GET' && method !== 'HEAD') { notice(); return json({error:'preview_read_only'},405); }
    return originalFetch(input, options);
  };
  // The static demo has no auth, websocket or service worker server.
  if (['/sign-in','/two-factor','/sign-out'].includes(location.pathname.slice(base.length).replace(/\/$/,''))) location.replace(base + '/leads');
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href]');
    if (!link) return;
    const url = new URL(link.href, location.href);
    if (url.origin === location.origin && /\/api\//.test(url.pathname)) { event.preventDefault(); notice(); }
  }, true);
})();
