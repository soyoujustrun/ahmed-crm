#!/usr/bin/env python3
"""Meaningful integrity and isolation checks for the inspection harness."""
import hashlib
import http.client
import json
import re
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from serve_local import Handler, ROOT, STATIC

class QuietHandler(Handler):
    def log_message(self, *args):
        pass

class LocalChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), QuietHandler)
        cls.port = cls.server.server_port
        cls.worker = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.worker.join()

    def request(self, method, path, headers=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.port, timeout=5)
        connection.request(method, path, headers=headers or {})
        response = connection.getresponse()
        result = response.status, dict(response.getheaders()), response.read()
        connection.close()
        return result

    def test_capture_hashes(self):
        manifest = json.loads((STATIC / 'capture-manifest.json').read_text())
        self.assertFalse(manifest['errors'])
        self.assertGreater(len(manifest['files']), 150)
        for item in manifest['files']:
            data = (STATIC / item['path']).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), item['sha256'], item['path'])

    def test_no_unrecorded_snapshot_files(self):
        manifest = json.loads((STATIC / 'capture-manifest.json').read_text())
        expected = {item['path'] for item in manifest['files']} | {'capture-manifest.json'}
        actual = {str(p.relative_to(STATIC)) for p in STATIC.rglob('*') if p.is_file()}
        self.assertEqual(actual, expected)

    def test_referenced_code_is_present(self):
        pattern = re.compile(r'''["'`]((?:\.{1,2}/|/?assets/)[A-Za-z0-9_./-]+\.(?:js|css))["'`]''')
        for module in (STATIC / 'assets').glob('*.js'):
            for ref in pattern.findall(module.read_text()):
                path = STATIC / ref.lstrip('/') if ref.startswith(('assets/', '/assets/')) else module.parent / ref
                self.assertTrue(path.is_file(), f'{module.name}: {ref}')

    def test_spa_routes_have_local_notice(self):
        status, headers, body = self.request('GET', '/leads')
        self.assertEqual(status, 200)
        self.assertIn(b'Local preview', body)
        self.assertIn(b'/ui/theme.css', body)
        self.assertIn(b'<title>Ahmed Homegrown CRM</title>', body)
        self.assertIn("connect-src 'self'", headers['Content-Security-Policy'])
        self.assertIn("worker-src 'none'", headers['Content-Security-Policy'])

    def test_theme_assets_are_served_without_path_escape(self):
        self.assertEqual(self.request('GET', '/ui/theme.css')[0], 200)
        self.assertEqual(self.request('GET', '/ui/theme.js')[0], 200)
        self.assertEqual(self.request('GET', '/ui/../README.md')[0], 403)

    def test_hr_list_contract(self):
        status, _, body = self.request('GET', '/api/hr/employees')
        self.assertEqual(status, 200)
        data = json.loads(body)
        self.assertEqual(data['items'], [])
        self.assertIsNone(data['nextCursor'])
        self.assertEqual(json.loads(self.request('GET', '/api/hr/leave')[2])['items'], [])

    def test_recovery_navigation_is_outside_application(self):
        body = self.request('GET', '/hr')[2].decode()
        self.assertIn('aria-label="Recovery navigation"', body)
        self.assertIn('href="/leads"', body)
        self.assertGreater(body.index('id="workspace-recovery"'), body.index('id="root"'))

    def test_sign_in_routes_open_workspace(self):
        for path in ['/sign-in', '/two-factor', '/sign-out']:
            status, headers, _ = self.request('GET', path)
            self.assertEqual(status, 302)
            self.assertEqual(headers['Location'], '/leads')

    def test_identity_is_synthetic(self):
        status, headers, body = self.request('GET', '/api/me')
        self.assertEqual(status, 200)
        identity = json.loads(body)
        self.assertEqual(identity['user']['email'], 'inspector@local.test')
        self.assertTrue(identity['localInspection'])
        self.assertEqual(headers['X-Local-Inspection'], 'synthetic-read-only')

    def test_unknown_api_is_not_silent_success(self):
        status, _, body = self.request('GET', '/api/not-implemented')
        self.assertEqual(status, 501)
        self.assertEqual(json.loads(body)['error'], 'local_not_implemented')

    def test_mutations_are_blocked(self):
        for method in ['POST', 'PATCH', 'PUT', 'DELETE']:
            with self.subTest(method=method):
                status, _, body = self.request(method, '/api/leads')
                self.assertEqual(status, 405)
                self.assertEqual(json.loads(body)['error'], 'local_read_only')

    def test_service_worker_not_served(self):
        self.assertEqual(self.request('GET', '/sw.js')[0], 404)

    def test_untrusted_host_rejected(self):
        self.assertEqual(self.request('GET', '/api/me', {'Host': 'untrusted.example'})[0], 403)

    def test_traversal_rejected(self):
        self.assertEqual(self.request('GET', '/../README.md')[0], 403)

if __name__ == '__main__':
    unittest.main(verbosity=2)
