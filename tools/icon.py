# The icon on a phone's Home Screen: the rewind sign the way a deck writes it, over the beach at first light.   python3 tools/icon.py
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance
src = Image.open('public/a/x/th_beach.jpg').convert('RGB'); w, h = src.size; S = 1024; k = S/h; im = src.resize((int(w*k), S), Image.BICUBIC); x0 = int(im.width*.10)
im = im.crop((x0, 0, x0 + S, S)).filter(ImageFilter.GaussianBlur(9)); im = ImageEnhance.Brightness(im).enhance(.72); im = ImageEnhance.Color(im).enhance(1.35)
def sign(dx):
    m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m); cx, cy, a, b = S/2 + 8 + dx, S/2, 226, 262
    for q in (-1, 0): d.polygon([(cx + q*b, cy), (cx + (q + 1)*b, cy - a), (cx + (q + 1)*b, cy + a)], fill=255)
    return m
put = lambda img, m, c, o: Image.composite(Image.new('RGB', (S, S), c), img, m.point(lambda v: int(v*o)))
im = put(im, sign(0).filter(ImageFilter.GaussianBlur(70)), (8, 9, 12), .62); im = put(im, sign(-18), (40, 200, 255), .78); im = put(im, sign(18), (255, 40, 70), .78); im = put(im, sign(0), (243, 241, 234), 1)
d = ImageDraw.Draw(im, 'RGBA')
for y in range(0, S, 16): d.rectangle([0, y, S, y + 5], fill=(0, 0, 0, 34))
for n in (512, 192, 180): im.resize((n, n), Image.LANCZOS).save(f'public/icon-{n}.png')
