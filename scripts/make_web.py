#!/usr/bin/env python3
"""Build the offline web bundle of Double Zero Club from the source HTML.

Source : downloads/Double Zero Club roulette.html  (single-file HTML, Google Fonts CDN)
Outputs: app/src/main/assets/public/index.html  (Android WebView asset)
         docs/play.html                         (playable demo on GitHub Pages)

Changes made to the source, nothing else:
  1. viewport meta gains viewport-fit=cover / maximum-scale=1 / user-scalable=no
  2. Google Fonts <link> tags are replaced by a locally bundled fonts/fonts.css
  3. .app gets safe-area padding (Capacitor SystemBars exposes --safe-area-inset-*)
  4. <meta name="theme-color"> added
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / "downloads" / "Double Zero Club roulette.html"
APP_OUT = ROOT / "work" / "double-zero-club" / "app" / "src" / "main" / "assets" / "public" / "index.html"
DOCS_OUT = ROOT / "work" / "double-zero-club" / "docs" / "play.html"

def transform(html: str) -> str:
    # 1. viewport
    old_vp = '<meta name="viewport" content="width=device-width, initial-scale=1">'
    new_vp = ('<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, '
              'user-scalable=no, viewport-fit=cover">\n<meta name="theme-color" content="#06131f">')
    assert html.count(old_vp) == 1
    html = html.replace(old_vp, new_vp)

    # 2. fonts -> local
    fonts_block = re.search(
        r'<link rel="preconnect" href="https://fonts\.googleapis\.com">\n'
        r'<link rel="preconnect" href="https://fonts\.gstatic\.com" crossorigin>\n'
        r'<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">', html)
    assert fonts_block, "Google Fonts link block not found"
    html = html.replace(fonts_block.group(0), '<link href="fonts/fonts.css" rel="stylesheet">')

    # 3. safe-area padding on .app (CSS variables set by Capacitor SystemBars, env() fallback on the web)
    old_app = ('  background:url("data:image/svg+xml')
    assert html.count(old_app) == 1
    pad = ('  padding:var(--safe-area-inset-top,env(safe-area-inset-top,0px)) '
           'var(--safe-area-inset-right,env(safe-area-inset-right,0px)) '
           'var(--safe-area-inset-bottom,env(safe-area-inset-bottom,0px)) '
           'var(--safe-area-inset-left,env(safe-area-inset-left,0px));\n')
    html = html.replace(old_app, pad + old_app)

    assert 'fonts.googleapis.com' not in html and 'fonts.gstatic.com' not in html
    return html

def main():
    html = SRC.read_text(encoding="utf-8")
    out = transform(html)
    for path in (APP_OUT, DOCS_OUT):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(out, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)} ({len(out.encode('utf-8')):,} bytes)")
    print(f"source {SRC.name}: {len(html.encode('utf-8')):,} bytes")

if __name__ == "__main__":
    main()
