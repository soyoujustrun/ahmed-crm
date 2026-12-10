#!/usr/bin/env python3
"""Capture public compiled JS/CSS, without authentication or API requests."""
import hashlib
import json
import re
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

ORIGIN = 'https://pe-crm-preview.ceo-eb8.workers.dev'
ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'vendor-preview'
MAX_FILES = 500
MAX_BYTES = 50 * 1024 * 1024
STATIC_EXTENSIONS = ('.js', '.css', '.png', '.svg', '.ico', '.woff', '.woff2', '.webmanifest', '.webp', '.avif')
REF = re.compile(r'''["'`]((?:\.{1,2}/|/?assets/|/icons/|/)[A-Za-z0-9_./-]+\.(?:js|css|png|svg|ico|woff2?|webmanifest|webp|avif))["'`]''')
HTML_REF = re.compile(r'''(?:src|href)=["']([^"']+\.(?:js|css|png|svg|ico|woff2?|webmanifest|webp|avif))["']''')

def main():
    DEST.mkdir(exist_ok=True)
    queue = deque([ORIGIN + '/'])
    seen = set()
    manifest = {'captured_at': datetime.now(timezone.utc).isoformat(), 'origin': ORIGIN,
                'kind': 'public compiled frontend only', 'authenticated': False,
                'files': [], 'errors': [], 'backend_included': False}
    total = 0
    while queue:
        url = queue.popleft()
        if url in seen:
            continue
        if len(seen) >= MAX_FILES:
            raise RuntimeError('Asset-count limit exceeded')
        seen.add(url)
        parts = urlsplit(url)
        if parts.netloc != urlsplit(ORIGIN).netloc:
            continue
        if parts.path not in ('/', '/favicon.ico', '/favicon-32.png', '/manifest.webmanifest', '/sw.js') and not (parts.path.startswith(('/assets/', '/icons/')) and parts.path.endswith(STATIC_EXTENSIONS)):
            continue
        try:
            relative = 'index.html' if parts.path == '/' else parts.path.lstrip('/')
            cached = DEST / relative
            if cached.is_file():
                data = cached.read_bytes()
            else:
                with urlopen(Request(url, headers={'User-Agent': 'PremiumEdge-ReadOnly-Review/1.0'}), timeout=25) as response:
                    if urlsplit(response.url).netloc != parts.netloc:
                        raise RuntimeError('Unexpected cross-origin redirect')
                    data = response.read(MAX_BYTES + 1)
            total += len(data)
            if total > MAX_BYTES:
                raise RuntimeError('Download-size limit exceeded')
            relative = 'index.html' if parts.path == '/' else parts.path.lstrip('/')
            path = DEST / relative
            if not path.resolve().is_relative_to(DEST.resolve()):
                raise RuntimeError('Unsafe asset path')
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            manifest['files'].append({'path': relative, 'url': url, 'bytes': len(data),
                                      'sha256': hashlib.sha256(data).hexdigest()})
            content = data.decode('utf-8', errors='replace') if parts.path.endswith(('.js', '.css', '.webmanifest')) or parts.path == '/' else ''
            refs = HTML_REF.findall(content) if parts.path == '/' else REF.findall(content)
            refs += re.findall(r'/assets/[A-Za-z0-9_./-]+\.(?:webp|avif|png|svg|woff2?)', content)
            if parts.path == '/':
                refs += re.findall(r'''(?:src|href)=["'](/[^"']+\.(?:ico|png|webmanifest))["']''', content)
            if parts.path.endswith('.css'):
                refs += re.findall(r'url\(["\']?(/[^)\"\']+)["\']?\)', content)
            if parts.path.endswith('.webmanifest'):
                refs += [icon['src'] for icon in json.loads(content).get('icons', [])]
            if '/sw.js' in content:
                refs.append('/sw.js')
            for ref in refs:
                queue.append(urljoin(ORIGIN + '/', ref) if ref.startswith('assets/') else urljoin(url, ref))
        except Exception as exc:
            manifest['errors'].append({'url': url, 'error': str(exc)})
    manifest['total_bytes'] = total
    (DEST / 'capture-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps({'files': len(manifest['files']), 'bytes': total, 'errors': manifest['errors']}))
    if manifest['errors']:
        raise SystemExit(1)

if __name__ == '__main__':
    main()
