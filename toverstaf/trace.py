import numpy as np, cv2
SRC = 'eenhoorn_bron.png'
def lineart(height_mm, line_mm=1.0):
    g = cv2.imread(SRC, cv2.IMREAD_GRAYSCALE)
    ink = (g < 110).astype(np.uint8)
    ink[:130, 630:] = 0                        # remove the UI heart button
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, 8)
    keep = np.zeros_like(ink)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] > 80: keep[lab == i] = 1
    ys, xs = np.nonzero(keep); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    keep = keep[y0-20:y1+21, x0-20:x1+21]
    px = height_mm/(y1-y0)                     # mm per pixel
    # measure native stroke width, then grow to line_mm
    dist = cv2.distanceTransform(keep, cv2.DIST_L2, 5)
    native = 2*np.percentile(dist[dist > 0], 97)
    up = 4; big = cv2.resize(keep*255, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    big = (big > 127).astype(np.uint8)
    grow = max(0.0, (line_mm/px - native)/2)*up
    if grow >= 1:
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*int(round(grow))+1,)*2)
        big = cv2.dilate(big, k)
    cs_, hier = cv2.findContours(big, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    polys = []
    for c in cs_:
        c = cv2.approxPolyDP(c, 0.6, True)[:, 0, :].astype(float)
        if len(c) < 3: continue
        c = c/up*px; c[:, 1] = -c[:, 1]       # image y down -> up
        polys.append(c)
    allp = np.vstack(polys); mn, mx = allp.min(0), allp.max(0)
    polys = [p - (mn+mx)/2 for p in polys]
    return polys, native*px, px
if __name__ == '__main__':
    p, nat, px = lineart(40)
    print(len(p), 'native stroke mm at 40mm tall:', round(nat, 2), 'mm/px', round(px, 4))
