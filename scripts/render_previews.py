#!/usr/bin/env python3
"""Render local previews of the profile README the way GitHub shows it (light or dark)."""
import argparse, re, subprocess, sys
from pathlib import Path
import markdown

ROOT = Path(__file__).resolve().parents[1]
CHROME = 'google-chrome'

CSS = """
body{{margin:0;background:{page};font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;font-size:16px;line-height:1.5;color:{fg}}}
.wrap{{width:{width}px;margin:0 auto;padding:24px 0}}
.md{{border:1px solid {border};border-radius:6px;padding:32px;background:{page}}}
.md h3{{font-size:1.25em;font-weight:600;margin:24px 0 16px;padding-bottom:.3em;border-bottom:1px solid {border};line-height:1.25}}
.md p{{margin:0 0 16px}} .md ul{{padding-left:2em;margin:0 0 16px}} .md li{{margin:.25em 0}}
.md a{{color:{link};text-decoration:none}} .md img{{max-width:100%;display:inline-block}}
.md picture{{display:block;margin:0 0 16px}} .md p[align=center]{{text-align:center}}
.md sub{{font-size:75%}} .md strong{{font-weight:600}}
.md details{{margin:0 0 16px}} .md summary{{cursor:pointer;font-weight:600}}
.md table{{border-collapse:collapse;margin:16px 0;display:block;width:max-content;max-width:100%;overflow:auto}}
.md th,.md td{{border:1px solid {border};padding:6px 13px}} .md tr:nth-child(2n){{background:{stripe}}}
.md code{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:85%;background:{codebg};padding:.2em .4em;border-radius:6px}}
"""
THEMES = {
 'light': dict(page='#ffffff', fg='#1f2328', border='#d1d9e0', link='#0969da', stripe='#f6f8fa', codebg='#eff1f3'),
 'dark': dict(page='#0d1117', fg='#f0f6fc', border='#3d444d', link='#4493f8', stripe='#151b23', codebg='#262c36'),
}

def pick_sources(html, theme, mobile):
    def choose(m):
        block = m.group(0)
        sources = re.findall(r'<source media="([^"]+)" srcset="([^"]+)"', block)
        fallback = re.search(r'<img src="([^"]+)"', block).group(1)
        chosen = fallback
        has_mobile = any('max-width' in m for m, _ in sources)
        for media, src in sources:
            wants_mobile = 'max-width' in media
            wants_dark = 'dark' in media
            if (wants_mobile == (mobile and has_mobile)) and wants_dark == (theme == 'dark'):
                chosen = src
        alt = re.search(r'alt="([^"]*)"', block)
        return f'<img src="{chosen}" width="100%" alt="{alt.group(1) if alt else ""}">'
    return re.sub(r'<picture>.*?</picture>', choose, html, flags=re.S)

def shot(html_path, png_path, width, height):
    subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars',
                    '--force-device-scale-factor=1', f'--window-size={width},{height}',
                    '--virtual-time-budget=4000', f'--screenshot={png_path}', html_path.as_uri()],
                   check=True, capture_output=True)

def trim(png_path, bg):
    from PIL import Image
    im = Image.open(png_path).convert('RGB')
    px = im.load(); w, h = im.size
    last = h - 1
    while last > 0 and all(px[x, last] == bg for x in range(0, w, 3)):
        last -= 1
    im.crop((0, 0, w, min(h, last + 25))).save(png_path)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=str(ROOT / 'previews'))
    args = ap.parse_args()
    out = Path(args.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    md = (ROOT / 'README.md').read_text()
    # python-markdown leaves Markdown inside <details> unparsed; GitHub renders it, so do the same here.
    def render_details(m):
        inner = markdown.markdown(re.sub(r'<summary>.*?</summary>', '', m.group(1), flags=re.S).strip(), extensions=['extra'])
        summary = re.search(r'<summary>.*?</summary>', m.group(0), flags=re.S).group(0)
        return '<details open>' + summary + '\n' + inner + '\n</details>'
    md = re.sub(r'<details>(.*?)</details>', render_details, md, flags=re.S)
    body = markdown.markdown(md, extensions=['extra', 'md_in_html'])
    for theme in ('light', 'dark'):
        for mobile in (False, True):
            width = 420 if mobile else 1000
            page = pick_sources(body, theme, mobile)
            page = page.replace('src="assets/', f'src="{(ROOT / "assets").as_uri()}/')
            css = CSS.format(width=width - 32, **THEMES[theme])
            html = f'<!doctype html><html><head><meta charset="utf-8"><style>{css}</style></head><body><div class="wrap"><article class="md">{page}</article></div></body></html>'
            name = f'profile-{"mobile-" if mobile else ""}{theme}'
            hp = out / f'{name}.html'; hp.write_text(html)
            shot(hp, out / f'{name}.png', width, 6000)
            trim(out / f'{name}.png', tuple(int(THEMES[theme]['page'][i:i+2], 16) for i in (1, 3, 5)))
            hp.unlink()
    # Individual SVG sections
    for svg in sorted((ROOT / 'assets').glob('*.svg')):
        import xml.etree.ElementTree as ET
        root = ET.parse(svg).getroot()
        w, h = int(float(root.get('width'))), int(float(root.get('height')))
        shot(svg, out / f'{svg.stem}.png', w, h)
    print('Previews written to', out)

if __name__ == '__main__':
    main()
