#!/usr/bin/env python3
"""Loopback-only inspection harness. Synthetic read fixtures, no backend mutations."""
import argparse
import json
import mimetypes
import re
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import importlib
import preview_fixtures

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / 'vendor-preview'
USER = {'id': '01AAAAAAAAAAAAAAAAAAAAAAAA', 'name': 'Local Inspector',
        'email': 'inspector@local.test', 'role': 'admin', 'twoFactorEnabled': False}
PERMISSIONS = sorted({'leads.settings', 'settings.bot', 'hr.pay_read', 'hr.pay_write', 'hr.sensitive', 'finance.reopen_period'} | set(re.findall(
    r'''["'`]((?:leads|deals|contacts|clients|bookings|inbox|tasks|viewings|users|agents|finance|expenses|hr|settings|ai|assistant|notifications|files|company|ops|digest)\.(?:read(?:_own|_all|_team|_pay|_sensitive)?|write(?:_own|_all|_team|_pay|_sensitive)?|manage|use|self|approve_team|pay|sensitive|export|delete|reveal|company|leads|ai|whatsapp))["'`]''',
    '\n'.join(p.read_text() for p in (STATIC / 'assets').glob('*.js')))))


def now():
    return datetime.now(timezone.utc).isoformat()


def fixture(path):
    extra = importlib.reload(preview_fixtures).get(path)
    if extra is not None:
        return extra
    if path == '/api/me':
        return {'user': USER, 'permissions': PERMISSIONS, 'demoMode': True,
                'twoFactor': {'state': 'ok', 'enrolled': False}, 'localInspection': True}
    if path == '/api/auth/demo-accounts':
        return {'accounts': [{'email': USER['email'], 'name': USER['name']}]}
    if path == '/api/notifications':
        return {'rows': [], 'nextCursor': None, 'unread': 0}
    if path == '/api/agents':
        return {'agents': []}
    if path == '/api/agents/me':
        return {'profile': None}
    if path == '/api/inbox/counts':
        return {'mine': 0, 'needsYou': 0, 'bot': 0, 'unassigned': 0, 'closed': 0, 'all': 0}
    if path == '/api/leads/views':
        return {'views': []}
    if path in ('/api/inbox/people', '/api/leads', '/api/contacts', '/api/clients',
                '/api/deals', '/api/invoices', '/api/payments', '/api/commissions',
                '/api/expenses'):
        return {'rows': [], 'nextCursor': None}
    if path == '/api/hr/employees':
        return {'items': [], 'nextCursor': None}
    if path in ('/api/hr/leave', '/api/hr/holidays'):
        return {'items': []}
    if path == '/api/hr/settings/sensitive-roles':
        return {'roles': ['admin', 'hr'], 'updatedAt': '2026-12-10T00:00:00Z'}
    if path == '/api/users':
        return {'users': [dict(USER, deactivatedAt=None)]}
    if path == '/api/inbox/quick-replies':
        return {'quickReplies': []}
    if path == '/api/inbox/templates':
        return {'templates': []}
    if path == '/api/overview':
        return {'generatedAt': now(), 'leads': {
            'byStage': {stage: 0 for stage in ['new', 'contacted', 'qualified', 'viewing',
                'offer_eoi', 'booking', 'spa', 'registration', 'won', 'lost']},
            'newPerDay': [], 'myTasks': {'overdue': 0, 'today': 0}, 'nextTasks': [],
            'unassigned': 0, 'needsReview': 0, 'slaBreaches7d': 0, 'bySource30d': []},
            'deals': {'scope': 'all', 'total': 0, 'stages': []},
            'finance': {'receivables': {'notDueFils': 0, 'overdueFils': 0,
                'notDueCount': 0, 'overdueCount': 0}, 'clientFunds': {'heldFils': 0, 'ledgerHeldFils': 0}}}
    if path == '/api/local/status':
        return {'mode': 'inspection-fixtures', 'readOnly': True, 'externalIntegrations': False,
                'vendorBackend': False, 'permissions': PERMISSIONS}
    return None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # Log request paths/status only, never request bodies or credentials.
        print(fmt % args, flush=True)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Local-Inspection', 'synthetic-read-only')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self'; connect-src 'self'; worker-src 'none'; frame-src 'self' blob:; form-action 'self'; base-uri 'self'; object-src 'none'")
        super().end_headers()

    def valid_host(self):
        return self.headers.get('Host') in (f'127.0.0.1:{self.server.server_port}',
                                            f'localhost:{self.server.server_port}')

    def send_bytes(self, status, data, content_type):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(data)

    def send_json(self, status, body):
        self.send_bytes(status, json.dumps(body).encode(), 'application/json; charset=utf-8')

    def do_GET(self):
        if not self.valid_host():
            return self.send_json(403, {'error': 'invalid_host'})
        path = urlsplit(self.path).path
        if path.rstrip('/') in ('/sign-in', '/two-factor', '/sign-out'):
            self.send_response(302)
            self.send_header('Location', '/leads')
            self.end_headers()
            return
        if path.startswith('/api/'):
            body = fixture(path)
            if body is None and re.search(r'/(deals|invoices|statements|bank)/[0-9A-Z]{26}', path):
                return self.send_json(404, {'error': 'not_found'})
            if body is None:
                return self.send_json(501, {'error': 'local_not_implemented',
                    'message': 'No inferred local contract has been implemented for this route.', 'path': path})
            return self.send_json(200, body)
        if path == '/sw.js':
            return self.send_json(404, {'error': 'service_worker_disabled_locally'})
        asset_root = ROOT / 'ui' if path.startswith('/ui/') else STATIC
        relative_path = path[len('/ui/'):] if path.startswith('/ui/') else path.lstrip('/')
        candidate = (asset_root / relative_path).resolve()
        if not candidate.is_relative_to(asset_root.resolve()):
            return self.send_json(403, {'error': 'invalid_path'})
        if path == '/' or (not candidate.is_file() and '.' not in Path(path).name):
            data = (STATIC / 'index.html').read_text()
            data = data.replace('<title>Premium Edge OS</title>', '<title>Ahmed Homegrown CRM</title>')
            data = re.sub(r'<script>try\{var s=localStorage.getItem\("pe-theme"\).*?</script>', '', data)
            data = re.sub(r'<link[^>]+rel="(?:icon|apple-touch-icon)"[^>]*>', '', data)
            data = data.replace('</head>', '<link rel="icon" type="image/svg+xml" href="/ui/favicon.svg"></head>')
            data = data.replace('</head>', '<link rel="stylesheet" href="/ui/theme.css"><script src="/ui/theme.js"></script></head>')
            data = data.replace('</body>', '<nav id="workspace-recovery" aria-label="Recovery navigation"><a href="/leads">← Back to workspace</a><a href="/">Overview</a></nav><aside id="local-inspection-notice">Local preview · Sample data · Form entries aren’t saved</aside></body>')
            return self.send_bytes(200, data.encode(), 'text/html; charset=utf-8')
        if not candidate.is_file():
            return self.send_json(404, {'error': 'local_asset_missing'})
        content_type = mimetypes.guess_type(candidate.name)[0] or 'application/octet-stream'
        return self.send_bytes(200, candidate.read_bytes(), content_type)

    def do_HEAD(self):
        self.do_GET()

    def reject_write(self):
        self.close_connection = True
        self.send_json(405, {'error': 'local_read_only',
            'message': 'This inspection harness does not implement mutations or contact external services.'})

    do_POST = reject_write
    do_PATCH = reject_write
    do_PUT = reject_write
    do_DELETE = reject_write
    do_OPTIONS = reject_write


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    print(f'Local inspection: http://127.0.0.1:{args.port} (synthetic read fixtures; no vendor backend)', flush=True)
    server.serve_forever()
