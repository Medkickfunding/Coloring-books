import cv2, numpy as np
from scipy import ndimage as ndi
def load(f): return cv2.imread(f'raw/{f}.webp', cv2.IMREAD_GRAYSCALE)
def ink(g): return g < 150

# Seal: give the plain right eye the same ringed look as the left eye
g = load('19_seal')
eye = g[405:525, 460:580].copy()                 # left eye with ring
small = cv2.resize(eye, None, fx=0.55, fy=0.55, interpolation=cv2.INTER_AREA)
small = cv2.resize(eye, None, fx=0.45, fy=0.45, interpolation=cv2.INTER_AREA)
lab, _ = ndi.label(ink(g)); nose = lab[430, 640]
disk = np.zeros_like(g); cv2.circle(disk, (662, 385), 34, 1, -1)
g[(disk > 0) & ink(g) & (lab != nose)] = 240
g[396:407, 625:660][g[396:407, 625:660] < 150] = 240      # erase plain dark eye only
h, w = small.shape; y0, x0 = 384 - h // 2, 658 - w // 2
g[y0:y0+h, x0:x0+w] = np.minimum(g[y0:y0+h, x0:x0+w], small)
cv2.imwrite('fixed/19_seal.png', g)

# Turtle: remove the arc wrapped around the left eye
g = load('17_turtle'); b = ink(g)
lab, _ = ndi.label(b); eyelab = lab[700, 900]
reg = np.zeros_like(b); reg[625:722, 812:990] = True
kill = reg & b & (lab != eyelab)
g[ndi.binary_dilation(kill, iterations=2) & (lab != eyelab)] = 245
cv2.imwrite('fixed/17_turtle.png', g)

# Giraffe: remove the two extra flaps beside the ears
g = load('12_giraffe')
right = np.array([(707, 200), (900, 200), (900, 420), (707, 420)], np.int32)
left = np.array([(225, 190), (291, 200), (291, 292), (312, 322), (322, 342), (300, 365), (225, 365)], np.int32)
for poly in (right, left):
    m = np.zeros_like(g); cv2.fillPoly(m, [poly], 255); g[m > 0] = 245
cv2.imwrite('fixed/12_giraffe.png', g)

# Koala: replace the scribbled leaf at the right branch tip with a clean leaf
g = load('10_koala')
g[700:890, 1190:1328] = 245
base, ang, L, W = np.array([1188.0, 795.0]), np.deg2rad(-38), 60, 30
u = np.array([np.cos(ang), np.sin(ang)]); v = np.array([-u[1], u[0]])
cen = base + u * L
xs = np.linspace(-L, L, 60)
top = [cen + u * x + v * W * (1 - (x / L) ** 2) for x in xs]
bot = [cen + u * x - v * W * (1 - (x / L) ** 2) for x in xs[::-1]]
pts = np.array(top + bot, np.int32)
cv2.fillPoly(g, [pts], 245)
cv2.polylines(g, [pts], True, 0, 18, cv2.LINE_AA)
cv2.line(g, tuple((base + u * 6).astype(int)), tuple((base + u * L * 1.35).astype(int)), 0, 12, cv2.LINE_AA)
cv2.imwrite('fixed/10_koala.png', g)
