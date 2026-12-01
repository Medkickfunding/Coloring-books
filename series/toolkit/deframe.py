import cv2, numpy as np
def longest_run(v):
    best=cur=0
    for x in v:
        cur = cur+1 if x else 0
        best = max(best, cur)
    return best
def deframe(src, dst, frac=0.62, zone=0.22, pad=10):
    g = cv2.imread(src, 0); H, W = g.shape; bw = g < 150
    top, bot, left, right = 0, H, 0, W
    for y in range(int(H*zone)):
        if longest_run(bw[y]) > frac*W: top = y
    for y in range(H-1, int(H*(1-zone)), -1):
        if longest_run(bw[y]) > frac*W: bot = y
    for x in range(int(W*zone)):
        if longest_run(bw[:, x]) > frac*H: left = x
    for x in range(W-1, int(W*(1-zone)), -1):
        if longest_run(bw[:, x]) > frac*H: right = x
    # also paper edges: a line in the zone counts even if shorter, if almost straight
    out = np.full_like(g, 255)
    y0, y1 = (top+pad if top else 0), (bot-pad if bot < H else H)
    x0, x1 = (left+pad if left else 0), (right-pad if right < W else W)
    out[y0:y1, x0:x1] = g[y0:y1, x0:x1]
    cv2.imwrite(dst, out)
    return (top, bot, left, right)
