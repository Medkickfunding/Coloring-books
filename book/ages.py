import os
import sys
from PIL import Image, ImageDraw, ImageFont
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); d = ImageDraw.Draw(im)
S = im.width / 816
cx, cy = (30 + 150) * S, (958 + 23) * S          # center of the bottom-left yellow pill
f = ImageFont.truetype(os.path.expanduser('~/.fonts/')+'Fredoka-Bold.ttf', int(27 * S))
d.text((cx, cy + 1 * S), 'AGES 3-5', font=f, fill=(75, 6, 77), anchor='mm')
im.save(out)
im.crop((0, int(900 * S), int(420 * S), im.height)).resize((420, 156)).save('/tmp/ages_zoom.png')
