"""Save each chart of docs/index.html as a light and a dark PNG in docs/img/.

    pip install playwright && playwright install chromium
    python scripts/screenshots.py          (or CHROME=/path/to/chrome python scripts/screenshots.py)
"""
import functools
import http.server
import os
import threading

from common import ROOT
from playwright.sync_api import sync_playwright

H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT / 'docs'))
H.func.log_message = lambda *a: None
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
(ROOT / 'docs/img').mkdir(exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get('CHROME'))
    for mode in ('light', 'dark'):
        pg = b.new_page(viewport=dict(width=1016, height=1400), device_scale_factor=2, color_scheme=mode)
        pg.on('pageerror', lambda e: (_ for _ in ()).throw(e))
        pg.goto(f'http://127.0.0.1:{srv.server_port}/')
        for n, name in enumerate(('speed-accuracy', 'languages', 'costs')):
            r = pg.locator('#charts section').nth(n).bounding_box()
            m = 20  # margin on every side, so labels that reach past the chart are not cut
            pg.screenshot(path=str(ROOT / f'docs/img/{name}-{mode}.png'), full_page=True,
                          clip=dict(x=r['x'] - m, y=r['y'] - m, width=r['width'] + 2 * m, height=r['height'] + 2 * m))
    b.close()
srv.shutdown()
print('wrote 6 images to docs/img/')
