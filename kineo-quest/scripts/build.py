"""Pixelates the Mochi the Moth assets and inlines them into a single index.html.

Usage: python scripts/build.py --pack path/to/Mochi_the_Moth_Asset_Packs
Requires Pillow (pip install pillow).

Every image is reduced to a 96 px character grid, then mapped onto one shared
96-colour palette so sprites, wardrobe layers and scenery match each other.
"""
import argparse, base64, io, json, os
from PIL import Image, ImageEnhance

ap = argparse.ArgumentParser(description='Build index.html from the Mochi the Moth asset pack.')
ap.add_argument('--pack', default='Mochi_the_Moth_Asset_Packs')
ap.add_argument('--template', default='src/app.template.html')
ap.add_argument('--out', default='index.html')
a = ap.parse_args()
R = a.pack.rstrip('/') + '/'
S = 96          # character cell size in pixels
store = {}      # key -> (rgb, alpha)

def reg(key, path, size=None):
    im = Image.open(R + path).convert('RGBA')
    size = size or (S, S)
    im = im.resize(size, Image.LANCZOS)
    rgb = ImageEnhance.Contrast(ImageEnhance.Color(im.convert('RGB')).enhance(1.2)).enhance(1.08)
    store[key] = (rgb, im.getchannel('A').point(lambda v: 255 if v > 128 else 0))

clip_m = {c['id']: c for c in json.load(open(R + '01_Animation/manifest.json'))['clips']}
CLIPS = ['idle', 'walk', 'squat', 'side-stretch-left', 'toe-touch-seated', 'quest-complete', 'wave']
for i in CLIPS:
    w, h = Image.open(R + clip_m[i]['atlas']).size
    reg('clip:' + i, clip_m[i]['atlas'], (w * S // 256, h * S // 256))
reg('stage', '03_Interface/scene/meadow-stage.png', (180, 91))
reg('mark', '03_Interface/identity/moth-mark.png', (32, 32))
wm = json.load(open(R + '02_Wardrobe/manifest.json'))
BASE = ['wings', 'back-leg', 'back-arm', 'body', 'front-leg', 'head', 'ruff', 'front-arm']
for k in BASE:
    reg('b:' + k, f'02_Wardrobe/base/{k}.png')
acc = {}
for x in wm['accessories']:
    acc[x['id']] = {'slot': x['slot'], 'layers': list(x['layers'])}
    for l, p in x['layers'].items():
        reg(f"a:{x['id']}:{l}", p)
for p in ['mint', 'honey', 'lavender', 'rose']:
    acc[p + '-wings'] = {'slot': 'wings', 'layers': ['wings']}
    reg(f'a:{p}-wings:wings', f'02_Wardrobe/accessories/wings/{p}.png')
combos = sorted(os.listdir(R + '02_Wardrobe/leg-combinations'))
for d in combos:
    for l in ('back-leg', 'front-leg'):
        reg(f'c:{d}:{l}', f'02_Wardrobe/leg-combinations/{d}/{l}.png')

# one shared palette built from the unique opaque colours of every asset
colours = set()
for rgb, al in store.values():
    colours.update(c for c, v in zip(rgb.getdata(), al.getdata()) if v)
colours = list(colours)
pal = Image.new('RGB', (len(colours), 1)); pal.putdata(colours)
P = pal.quantize(colors=96, method=Image.MEDIANCUT, dither=Image.NONE)

def enc(key):
    rgb, al = store[key]
    q = rgb.quantize(palette=P, dither=Image.NONE).convert('RGBA')
    q.putalpha(al)
    b = io.BytesIO(); q.save(b, 'PNG', optimize=True)
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()

clips = {i: dict(src=enc('clip:' + i), n=clip_m[i]['frameCount'], ms=clip_m[i]['durationsMs'][0],
                 loop=clip_m[i]['loop'], cols=8) for i in CLIPS}
img = dict(stage=enc('stage'), mark=enc('mark'))
wd = dict(
    base={k: enc('b:' + k) for k in BASE},
    acc={i: dict(slot=v['slot'], layers={l: enc(f'a:{i}:{l}') for l in v['layers']}) for i, v in acc.items()},
    combos={d: {l: enc(f'c:{d}:{l}') for l in ('back-leg', 'front-leg')} for d in combos},
    outfits=[dict(id=o['id'], items=o['items'], wings=o.get('wingPalette')) for o in wm['outfits']])
h = open(a.template).read()
for k, v in (('__CLIPS__', clips), ('__IMG__', img), ('__WD__', wd)):
    h = h.replace(k, json.dumps(v))
open(a.out, 'w').write(h)
print(f'{len(h) / 1e6:.2f} MB written to {a.out}')
