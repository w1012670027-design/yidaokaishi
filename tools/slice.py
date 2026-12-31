import base64, io, json, sys
from collections import deque
from PIL import Image, ImageFilter

ART = sys.argv[1] if len(sys.argv) > 1 else 'art'
STONES = ART + '/rough_stones_sheet_1798722391144.jpg'
JADE = ART + '/jade_faces_sheet_1798722417044.jpg'
OUT = '/home/antigravity/yidaokaishi/'

def b64(img, q=80):
    buf = io.BytesIO(); img.save(buf, 'WEBP', quality=q); return 'data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode()

def cut_bg(cell):
    """Flood-fill near-white/light-gray background (incl. soft shadow) from the borders."""
    cell = cell.convert('RGB'); w, h = cell.size; px = cell.load()
    def bg(p):
        r, g, b = p; return min(r, g, b) > 200 and max(r, g, b) - min(r, g, b) < 22
    mask = Image.new('L', (w, h), 255); m = mask.load(); q = deque()
    for x in range(w): q += [(x, 0), (x, h - 1)]
    for y in range(h): q += [(0, y), (w - 1, y)]
    seen = set()
    while q:
        x, y = q.popleft()
        if (x, y) in seen or not (0 <= x < w and 0 <= y < h): continue
        seen.add((x, y))
        if not bg(px[x, y]): continue
        m[x, y] = 0; q += [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
    out = cell.convert('RGBA'); out.putalpha(mask)
    return out.crop(out.getbbox())

s = Image.open(STONES); W, H = s.size; cw, ch = W // 3, H // 3
stones = []
for r in range(3):
    for c in range(3):
        img = cut_bg(s.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)))
        img.thumbnail((320, 320)); stones.append(b64(img, 82))

j = Image.open(JADE); W, H = j.size; cw, ch = W / 4, H / 3
faces = []
for r in range(3):
    for c in range(4):
        x0, y0 = c * cw, r * ch; ins = cw * 0.12
        img = j.crop((int(x0 + ins), int(y0 + ins), int(x0 + cw - ins), int(y0 + ch - ins))).resize((256, 256))
        faces.append(b64(img, 80))

open(OUT + 'assets.js', 'w').write('const IMG=' + json.dumps({'stones': stones, 'faces': faces}) + ';')
print('ok', sum(map(len, stones + faces)) // 1024, 'KB')
