#!/usr/bin/env python3
"""Build the offline package of the current version.

    python3 tools/build_offline.py

Writes dist/solar-designer-v<version>.zip holding one HTML file with the fonts
and the Excel library embedded (no internet needed), README.txt, install.bat and
THIRD-PARTY-NOTICES.txt. The version comes
from `const VERSION` in index.html and must have a section in CHANGELOG.md.
"""
import base64, pathlib, re, urllib.request, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
TPL = ROOT / 'tools' / 'offline'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'


def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


html = (ROOT / 'index.html').read_text(encoding='utf-8')
ver = re.search(r"const VERSION='(\d+\.\d+\.\d+)'", html).group(1)
notes = re.search(rf'^## {re.escape(ver)} .*?\n(.*?)(?=^## |\Z)', (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8'), re.S | re.M)
assert notes, f'CHANGELOG.md has no section for {ver}'

# fonts: the Arabic and Latin subsets of every family the page loads, inlined as base64
link = re.search(r'<link data-own rel="preconnect" href="https://fonts\.googleapis\.com">\n'
                 r'<link data-own rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\n'
                 r'<link data-own rel="stylesheet" href="(https://fonts\.googleapis\.com/css2[^"]*)">\n', html)
css = fetch(link.group(1).replace('&amp;', '&')).decode()
faces, fams = [], set()
for subset, body in re.findall(r'/\* (\S+) \*/\s*@font-face \{(.*?)\}', css, re.S):
    if subset not in ('arabic', 'latin'):
        continue
    fam = re.search(r"font-family: '([^']+)'", body).group(1)
    weight = re.search(r'font-weight: ([^;]+);', body).group(1)
    url = re.search(r'url\((\S+?\.woff2)\)', body).group(1)
    rng = re.search(r'unicode-range: ([^;]+);', body).group(1)
    data = fetch(url)
    assert data[:4] == b'wOF2', url
    print(f'  {fam:18} {subset:7} {len(data) // 1024} KB')
    fams.add(fam)
    faces.append(f"@font-face{{font-family:'{fam}';font-style:normal;font-weight:{weight};font-display:swap;"
                 f"src:url(data:font/woff2;base64,{base64.b64encode(data).decode()}) format('woff2');unicode-range:{rng}}}")
assert len(faces) == 2 * len(fams) and len(fams) == link.group(1).count('family='), (len(faces), fams)
html = html.replace(link.group(0), '<style data-own>\n/* ' + ', '.join(sorted(fams)) +
                    ' (SIL Open Font License), embedded so the page works offline */\n' + '\n'.join(faces) + '\n</style>\n')
assert 'https://fonts.' not in html

# the Excel library: the page loads vendor/<file> on first use, unless XLSX is already defined, as it is here
lib = re.search(r"sc\.src='(vendor/xlsx-[\d.]+\.mini\.min\.js)'", html).group(1)
js = (ROOT / lib).read_text(encoding='utf-8')
assert '</script' not in js.lower() and js.startswith('/*! xlsx.js'), lib
html = html.replace('</head>', f'<script data-own>\n/* SheetJS Community Edition, Apache License 2.0: see THIRD-PARTY-NOTICES.txt */\n{js}\n</script>\n</head>', 1)
print(f'  {lib.split("/")[-1]:30} {len(js) // 1024} KB')

name = f'solar-designer-v{ver}'
readme = (TPL / 'README.txt').read_text(encoding='utf-8').replace('{VERSION}', ver).replace('{NOTES}', notes.group(1).strip())
install = (TPL / 'install.bat').read_text(encoding='ascii').replace('{VERSION}', ver)
out = ROOT / 'dist' / f'{name}.zip'
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr(f'{name}/solar-designer.html', html)
    z.writestr(f'{name}/README.txt', '\ufeff' + readme.replace('\r\n', '\n').replace('\n', '\r\n'))
    z.writestr(f'{name}/install.bat', install.replace('\r\n', '\n').replace('\n', '\r\n'))
    z.writestr(f'{name}/THIRD-PARTY-NOTICES.txt', '\ufeff' + (ROOT / 'vendor' / 'THIRD-PARTY-NOTICES.txt').read_text(encoding='utf-8').replace('\r\n', '\n').replace('\n', '\r\n'))
print(f'wrote {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB), version {ver}')
