"""Rebuilds public/bushveld and public/winter from finished single-page builds.
usage: python3 scripts/assemble.py <bushveld site folder> <winter site folder>"""
import re, shutil, sys, pathlib
from PIL import Image
out = pathlib.Path(__file__).resolve().parent.parent / 'public'
for src, name, other, label in ((sys.argv[1], 'bushveld', 'winter', 'The Winter Valley'), (sys.argv[2], 'winter', 'bushveld', 'The Bushveld')):
    d = out / name
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(src, d)
    h = (d / 'index.html').read_text()
    h, a = re.subn(r'<link rel="stylesheet" href="https://fonts\.googleapis[^>]*>', '<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="/fonts/fonts.css">', h, count=1)
    h, b = re.subn(r'<nav aria-label="Main">', '<nav aria-label="Main"><a href="/">Choose valley</a>', h, count=1)
    h, c = re.subn(r'<a href="#top">([^<]*)</a>', rf'<a href="#top">\1</a><a href="/{other}/">Visit {label}</a>', h, count=1)
    h = h.replace('<html lang="en">', '<html lang="en-GB">', 1)
    assert a and b, (name, a, b, c)
    print(name, 'footer link' if c else 'no footer link')
    for f in d.glob('*.jpg'):  # lighter pictures, plus a phone size for the full-screen ones
        im = Image.open(f).convert('RGB'); im.save(f.with_suffix('.webp'), quality=80, method=5)
        if f.stem.startswith('l-'): im.crop((420, 0, 1300, 900)).save(d / f'{f.stem}-s.webp', quality=78, method=5)
        f.unlink()
    h = re.sub(r'((?:[lrsy]-(?:\$\{[^}]+\}|[a-z]+)))\.jpg', r'\1.webp', h)
    h = h.replace('f.src = s[0];', "f.src = innerWidth < 700 ? s[0].replace(/(l-.*)\\.webp/, '$1-s.webp') : s[0];")
    print(name, 'jpg names left:', len(re.findall(r'[lrsy]-[^\s"`]*\.jpg', h)), 'phone pictures:', '-s.webp' in h)
    (d / 'index.html').write_text(h)
