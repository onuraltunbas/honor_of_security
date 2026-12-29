#!/usr/bin/env python3
"""Polite sitemap crawler (stdlib). Usage: crawl.py https://site OUTDIR [MAX]"""
import sys, re, json, time, html, pathlib, urllib.request, urllib.error
from urllib.parse import urlsplit
base, out, limit = sys.argv[1].rstrip('/'), pathlib.Path(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 100
DELAY = 3
host = urlsplit(base).hostname.removeprefix('www.')
own = lambda u: (urlsplit(u).hostname or '').removeprefix('www.') == host
(out / 'pages').mkdir(parents=True, exist_ok=True)
def get(u):
    t = time.time()
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (site review)'}), timeout=30)
    except urllib.error.HTTPError as e: r = e
    except OSError as e: return 0, {}, str(e).encode(), 0
    try: b = r.read()
    except Exception as e: return 0, {}, str(e).encode(), 0
    return r.status, dict(r.headers), b, round(time.time() - t, 3)
queue, seen, urls = [base + '/sitemap.xml'], set(), [base + '/']
while queue and len(seen) < 20:
    s = queue.pop(0)
    if s in seen or not own(s): continue
    seen.add(s); body = get(s)[2].decode('utf8', 'ignore'); time.sleep(DELAY)
    locs = [html.unescape(x.strip()) for x in re.findall(r'<loc>(.*?)</loc>', body, re.S)]
    (queue if '<sitemapindex' in body else urls).extend(locs)
urls = [u for u in dict.fromkeys(x.split('#')[0] for x in urls) if own(u)][:limit]
bad = 0
with open(out / 'crawl.jsonl', 'w') as log:
    for i, u in enumerate(urls):
        code, head, body, sec = get(u)
        f = out / 'pages' / f'{i:04d}.html'; f.write_bytes(body)
        log.write(json.dumps({'url': u, 'code': code, 'seconds': sec, 'bytes': len(body), 'headers': head, 'file': str(f)}) + '\n'); log.flush()
        print(code, sec, u)
        if code == 429: sys.exit('Stopped: rate limited')
        bad = bad + 1 if code == 0 or code >= 500 else 0
        if bad >= 2: sys.exit('Stopped: repeated server errors')
        time.sleep(DELAY)
