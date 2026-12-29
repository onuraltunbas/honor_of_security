#!/usr/bin/env python3
"""Plain report builder (stdlib). Usage: report.py report.json report.pdf"""
import sys, json, html, shutil, subprocess, pathlib, datetime
d = json.load(open(sys.argv[1], encoding='utf8')); out = pathlib.Path(sys.argv[2]).resolve()
e = lambda x: html.escape(str(x)); L = d['labels']
def table(rows, head=None):
    h = '<tr>' + ''.join(f'<th>{e(c)}</th>' for c in head) + '</tr>' if head else ''
    return '<table>' + h + ''.join('<tr>' + ''.join(f'<td>{e(c)}</td>' for c in r) + '</tr>' for r in rows) + '</table>'
def section(s):
    b = ''.join(f'<p>{e(p)}</p>' for p in s.get('text', []))
    if s.get('list'): b += '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in s['list']) + '</ul>'
    if s.get('table'): b += table(s['table'][1:], s['table'][0])
    return f'<h1>{e(s["title"])}</h1>' + b
F = d['findings']
for i, f in enumerate(F, 1): f.setdefault('id', f'F-{i:02d}')
count = [(s, sum(f['severity'] == s for f in F)) for s in d['severities']]
assert sum(n for _, n in count) == len(F), 'a finding has a severity missing from "severities"'
now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
keys = ['severity', 'component', 'description', 'impact', 'evidence', 'recommendation']
g = f'<div class="cover"><h1>{e(d["title"])}</h1><p>{e(d["target"])}</p>' + table([(L['author'], d['author']), (L['date'], d.get('date') or now), (L['version'], d['version']), (L['recipient'], d['recipient'])]) + '</div>'
parts = [s['title'] for s in d['before']] + [L['list'], L['details']] + [s['title'] for s in d['after']]
g += f'<h1>{e(L["contents"])}</h1><ol>' + ''.join(f'<li>{e(p)}</li>' for p in parts) + '</ol>' + ''.join(map(section, d['before']))
g += f'<h1>{e(L["list"])}</h1>' + table(count + [(L['total'], len(F))]) + table([(f['id'], f['title'], f['severity']) for f in F], ['ID', L['finding'], L['severity']])
g += f'<h1>{e(L["details"])}</h1>' + ''.join(f'<div class="f"><h2>{e(f["id"])} {e(f["title"])}</h2>' + table([(L[k], f[k]) for k in keys]) + '</div>' for f in F)
g += ''.join(map(section, d['after']))
css = '@page{size:A4;margin:20mm}body{font:10pt/1.5 Arial,sans-serif;color:#000}h1{font-size:15pt;border-bottom:1px solid #000;margin-top:24pt;break-after:avoid}h2{font-size:11pt;break-after:avoid}table{width:100%;border-collapse:collapse;margin:8pt 0}td,th{border:1px solid #777;padding:4pt;text-align:left;vertical-align:top;overflow-wrap:anywhere}.f td:first-child{width:25%}tr,.f{break-inside:avoid}.cover{padding-top:60mm;break-after:page}.cover h1{font-size:24pt;border:0}'
page = out.with_suffix('.html')
page.write_text(f'<!doctype html><html lang="{e(d["lang"])}"><meta charset="utf-8"><title>{e(d["title"])}</title><style>{css}</style>{g}</html>', encoding='utf8')
c = next(filter(None, map(shutil.which, ['google-chrome', 'chromium', 'chromium-browser', 'chrome', 'msedge'])), None)
if not c and pathlib.Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome').exists(): c = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
if not c: sys.exit(f'Chrome not found. Open {page} in a browser and print it to PDF.')
subprocess.run([c, '--headless', '--no-pdf-header-footer', f'--print-to-pdf={out}', page.as_uri()], check=True, stderr=subprocess.DEVNULL)
print(out)
