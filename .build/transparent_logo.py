from PIL import Image
from collections import deque
import math, sys

source, target = sys.argv[1:3]
im = Image.open(source).convert("RGBA")
w, h = im.size
pixels = im.load()
# Estimate the flat cream background from the four corners.
samples = []
for ox, oy in ((0, 0), (w-12, 0), (0, h-12), (w-12, h-12)):
    for x in range(ox, ox+12):
        for y in range(oy, oy+12):
            samples.append(pixels[x, y][:3])
bg = tuple(round(sum(c[i] for c in samples)/len(samples)) for i in range(3))
threshold = 42
seen = bytearray(w*h)
queue = deque()

def near_background(x, y):
    r, g, b, _ = pixels[x, y]
    return math.sqrt((r-bg[0])**2 + (g-bg[1])**2 + (b-bg[2])**2) <= threshold

# Flood-fill only background pixels connected to the image border.
for x in range(w):
    for y in (0, h-1):
        k = y*w+x
        if not seen[k] and near_background(x, y):
            seen[k] = 1
            queue.append((x, y))
for y in range(h):
    for x in (0, w-1):
        k = y*w+x
        if not seen[k] and near_background(x, y):
            seen[k] = 1
            queue.append((x, y))
while queue:
    x, y = queue.popleft()
    for nx, ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
        if 0 <= nx < w and 0 <= ny < h:
            k = ny*w+nx
            if not seen[k] and near_background(nx, ny):
                seen[k] = 1
                queue.append((nx, ny))
for y in range(h):
    for x in range(w):
        if seen[y*w+x]:
            r, g, b, _ = pixels[x, y]
            pixels[x, y] = (r, g, b, 0)
im.save(target, "WEBP", quality=92, method=6)
print(f"Background removido: {sum(seen)} pixels; fundo estimado {bg}.")
