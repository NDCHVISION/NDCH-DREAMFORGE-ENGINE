"""Contact sheet of plates at given song times, both formats, to check framing before a full render."""
import sys
from PIL import Image, ImageDraw
import numpy as np
import timeline as T

out = sys.argv[1]
fmt = sys.argv[2]
times = [float(x) for x in sys.argv[3:]]
W, H = T.FMT[fmt]
tw = 270 if fmt == 'v' else 480
th = int(tw * H / W)
cols = 6
rows = (len(times) + cols - 1) // cols
sheet = Image.new('RGB', (cols * tw, rows * (th + 22)), (20, 20, 20))
d = ImageDraw.Draw(sheet)
for i, t in enumerate(times):
    img = Image.fromarray((T.frame(t, fmt) * 255).astype(np.uint8)).resize((tw, th), Image.LANCZOS)
    x, y = (i % cols) * tw, (i // cols) * (th + 22)
    sheet.paste(img, (x, y))
    d.text((x + 4, y + th + 4), f'{int(t // 60)}:{t % 60:05.2f}', fill=(230, 200, 120))
sheet.save(out)
print(out)
