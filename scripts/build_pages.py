#!/usr/bin/env python3
"""Export the isolated frontend preview for static GitHub Pages hosting."""
import argparse
import json
import re
import shutil
from pathlib import Path
from serve_local import ROOT, STATIC, fixture


def build(base='/ahmed-crm'):
    base = '/' + base.strip('/') if base.strip('/') else ''
    output = ROOT / 'dist'
    if output.exists():
        shutil.rmtree(output)
    output.mkdir()
    shutil.copytree(STATIC / 'assets', output / 'assets')
    shutil.copytree(ROOT / 'ui', output / 'ui')
    paths = set()
    for source in [ROOT / 'scripts/serve_local.py', ROOT / 'scripts/preview_fixtures.py']:
        paths.update(re.findall(r'''["'](/api/[a-zA-Z0-9_/-]+)["']''', source.read_text()))
    responses = {path: fixture(path) for path in sorted(paths) if fixture(path) is not None}
    (output / 'ui/demo-data.js').write_text('window.AHMED_FIXTURES=' + json.dumps(responses, ensure_ascii=False) + ';\n')
    entry = output / 'assets/index-DxqzxySP.js'
    code = entry.read_text()
    patches = {
        'Sc=function(e){return`/`+e}': 'Sc=function(e){return' + json.dumps(base + '/') + '+e}',
        'Nr({routeTree:Uf,': 'Nr({basepath:' + json.dumps(base or '/') + ',routeTree:Uf,',
        'open(){if(!this.running)return;': 'open(){return;',
        'if(`serviceWorker`in navigator)': 'if(false)',
    }
    for old, new in patches.items():
        if code.count(old) != 1:
            raise ValueError('Captured application changed: expected exactly one ' + old)
        code = code.replace(old, new)
    entry.write_text(code)
    # Keep the captured baseline untouched; adjust only exported asset URLs.
    for path in (output / 'assets').iterdir():
        if path.suffix in ('.js', '.css'):
            code = path.read_text()
            code = re.sub(r'''(["'`(])/assets/''', lambda m: m[1] + base + '/assets/', code)
            code = re.sub(r'''(["'`(])/(?:icons|fonts)/''', lambda m: m[0][0] + base + m[0][1:], code)
            code = code.replace('`/logo-dark.', '`' + base + '/logo-dark.').replace('`/logo-light.', '`' + base + '/logo-light.')
            path.write_text(code)
    html = (STATIC / 'index.html').read_text()
    html = html.replace('<title>Premium Edge OS</title>', '<title>Ahmed Homegrown CRM</title>').replace('data-theme="dark"', 'data-theme="light"')
    html = re.sub(r'<script>try\{var s=localStorage.getItem\("pe-theme"\).*?</script>', '', html)
    html = re.sub(r'<link[^>]+(?:rel="(?:icon|apple-touch-icon|manifest)"|href="/api/me")[^>]*>', '', html)
    html = html.replace('href="/assets/', 'href="' + base + '/assets/').replace('src="/assets/', 'src="' + base + '/assets/')
    html = html.replace('content="#000000"', 'content="#ffffff"')
    bootstrap = '<base href="' + base + '/"><script>window.AHMED_BASE=' + json.dumps(base) + ';</script>'
    bootstrap += '<script src="' + base + '/ui/demo-data.js"></script><script src="' + base + '/ui/demo-runtime.js"></script>'
    bootstrap += '<link rel="icon" type="image/svg+xml" href="' + base + '/ui/favicon.svg">'
    bootstrap += '<link rel="stylesheet" href="' + base + '/ui/theme.css"><script src="' + base + '/ui/theme.js"></script>'
    html = html.replace('<script type="module"', bootstrap + '<script type="module"', 1)
    html = html.replace('</body>', '<nav id="workspace-recovery" aria-label="Recovery navigation"><a href="' + base + '/leads">← Back to workspace</a><a href="' + base + '/">Overview</a></nav></body>')
    (output / 'index.html').write_text(html)
    (output / '404.html').write_text(html)
    # Static paths render directly with HTTP 200; 404.html covers record detail routes.
    routes = json.loads((ROOT / 'docs/page-routes.json').read_text()) + ['/sign-in', '/two-factor']
    for route in routes:
        if route != '/' and '$' not in route:
            destination = output / route.strip('/') / 'index.html'
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(html)
    (output / '.nojekyll').touch()
    print(f'Built {len(routes)} preview routes at {output}; base={base or "/"}')
    return output

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', default='/ahmed-crm')
    build(parser.parse_args().base)
