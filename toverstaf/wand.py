import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, Mesh, JoinType

# ---------------- parameters (mm) ----------------
TOTAL   = 200.0     # wand length when screwed together
T       = 10.0      # thickness of one heart half (heart = 20 mm)
HEART_W = 72.0
TIP_Y   = 12.0      # heart tip height above neck bottom
NECK_R  = 12.0      # neck / stick shoulder radius
P, D    = 3.5, 1.3  # thread pitch / depth
R_MAJ   = 7.0       # male major radius (M14-ish)
STUD    = 12.0      # stud length
SOCKET  = 13.0      # socket depth
CLR     = 0.4       # radial thread clearance
INLAY   = 0.4       # unicorn depth (2 layers @0.2)
CH      = 1.2       # face chamfer
SEG     = 128

def cs(pts):
    p = np.asarray(pts, float)
    c = CrossSection([p.tolist()])
    return c if c.area() > 0 else CrossSection([p[::-1].tolist()])

# ---------------- heart outline ----------------
t = np.linspace(0, 2*np.pi, 361)[:-1]
s = HEART_W/32
hx = 16*np.sin(t)**3*s
hy = (13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))*s
hy += TIP_Y + 17*s
HEART = cs(np.c_[hx, hy])
TOP_Y = hy.max()
LS = TOTAL - TOP_Y            # stick shoulder height
print(f"heart top {TOP_Y:.1f}  stick shoulder {LS:.1f}")

# ---------------- thread ----------------
def thread(r_maj, depth, length, chamfer_top=True, n=SEG, dz=0.1):
    """threaded rod along +Z from 0..length, trapezoid profile"""
    zs = np.arange(0, length+1e-9, dz); zs[-1] = length
    th = np.linspace(0, 2*np.pi, n, endpoint=False)
    Z, TH = np.meshgrid(zs, th, indexing='ij')
    u = ((Z - P*TH/(2*np.pi)) % P)/P
    prof = np.interp(u, [0, .3, .5, .8, 1], [0, 1, 1, 0, 0])
    r = r_maj - depth + depth*prof
    if chamfer_top: r = np.minimum(r, r_maj-depth + (length - Z)*1.0 + 0.2)
    r = np.minimum(r, r_maj-depth + Z*1.0 + 0.2) if not chamfer_top else r
    V = np.stack([r*np.cos(TH), r*np.sin(TH), Z], -1).reshape(-1, 3)
    nz = len(zs); idx = lambda i, j: i*n + (j % n)
    tris = []
    for i in range(nz-1):
        for j in range(n):
            a, b, c, d = idx(i,j), idx(i,j+1), idx(i+1,j), idx(i+1,j+1)
            tris += [[a, b, d], [a, d, c]]
    bc, tc = len(V), len(V)+1
    V = np.vstack([V, [0,0,0], [0,0,length]])
    for j in range(n):
        tris.append([bc, idx(0,j+1), idx(0,j)])
        tris.append([tc, idx(nz-1,j), idx(nz-1,j+1)])
    return Manifold(Mesh(vert_properties=V.astype(np.float32),
                         tri_verts=np.array(tris, np.uint32)))

# ---------------- stick ----------------
prof = [(0,0),(10.4,0),(11,0.6),(13,14),(13,16),(12,18),(13,20),(12,22),(11.5,26),
        (10,40),(9.5,70),(9,95),(10.5,99),(10.5,101),(9.5,104),(10.5,107),(9.5,110),
        (10.5,113),(9.5,116),(NECK_R,LS-2.5),(NECK_R,LS-0.6),(NECK_R-0.6,LS),(0,LS)]
stick = cs(prof).revolve(SEG)
stud = thread(R_MAJ, D, STUD).translate([0,0,LS])
stick = stick + stud + Manifold.cylinder(1.5, R_MAJ-D+0.8, R_MAJ-D, SEG).translate([0,0,LS-0.01])

# ---------------- heart (assembled coords: Y up = wand axis, Z = thickness) ----
def chamfered_extrude(sec, z0, z1, ch, step=0.2):
    parts = []
    k = int(round(ch/step))
    for i in range(k):                         # bottom face chamfer
        parts.append(sec.offset(-(ch - i*step), JoinType.Round).extrude(step).translate([0,0,z0+i*step]))
        parts.append(sec.offset(-(ch - i*step), JoinType.Round).extrude(step).translate([0,0,z1-(i+1)*step]))
    parts.append(sec.extrude(z1-z0-2*ch).translate([0,0,z0+ch]))
    return Manifold.batch_boolean(parts, manifold3d.OpType.Add)
import manifold3d
heart = chamfered_extrude(HEART, -T, T, CH)
# neck: circle r=12 clipped to slab, with 45deg flanks near the faces (no support)
circ = CrossSection.circle(NECK_R, SEG)
w0 = np.sqrt(NECK_R**2 - T**2)
clip = cs([(-w0,-T),(w0,-T),(w0+2*T,T*0),(w0,T),(-w0,T),(-w0-2*T,0)])
neck2d = circ ^ clip
neck = neck2d.extrude(TIP_Y+8).rotate([-90,0,0])     # extrude along +Y
heart = heart + neck
cutter = thread(R_MAJ+CLR, D, SOCKET+1, chamfer_top=True).translate([0,0,-1]).rotate([-90,0,0])
cutter = cutter + Manifold.cylinder(2.0, R_MAJ+CLR+0.8, R_MAJ-D+CLR, SEG).translate([0,0,-1]).rotate([-90,0,0])
heart = heart - cutter

# ---------------- unicorn head (facing right, ~40 mm tall) ----------------
import trace as TR
from manifold3d import FillRule
U_H, U_LINE = 36.0, 1.1         # unicorn height (mm) and line width (mm, >= 2 lines with 0.4 nozzle)
polys, _, _ = TR.lineart(U_H, U_LINE)
uni = CrossSection([p.tolist() for p in polys], FillRule.EvenOdd)
UCENTER = (-1.9, 45.4)
uni = uni.translate(list(UCENTER))
print('unicorn fits inside heart (2.5 mm margin):', (uni - HEART.offset(-2.5, JoinType.Round)).area() < 1e-6, 'area', round(uni.area(),1))
uni_front = uni.extrude(INLAY).translate([0,0,T-INLAY])                  # +Z face (half B)
uni_back  = uni.mirror([1,0]).extrude(INLAY).translate([0,0,-T])       # -Z face (half A), mirrored so it reads right from outside

# ---------------- split + click pins ----------------
A = heart.trim_by_plane([0,0,-1], 0)    # z <= 0
B = heart.trim_by_plane([0,0,1], 0)     # z >= 0
pins = [(-22, TIP_Y+17*s+8), (22, TIP_Y+17*s+8), (0, TIP_Y+22)]
def pin():
    p = Manifold.cylinder(4.0, 2.5, 2.5, 48)
    p = p + Manifold.cylinder(0.5, 2.5, 2.68, 48).translate([0,0,2.2]) \
          + Manifold.cylinder(0.5, 2.68, 2.5, 48).translate([0,0,2.7])
    p = p - (Manifold.cylinder(0.6, 3, 3, 48) - Manifold.cylinder(0.6, 2.5, 1.9, 48)).translate([0,0,3.4])
    return p
for (x,y) in pins:
    A = A + pin().translate([x,y,-0.01])
    B = B - Manifold.cylinder(4.5, 2.62, 2.62, 48).translate([x,y,-0.01])

A_body, A_uni = A - uni_back, A ^ uni_back
B_body, B_uni = B - uni_front, B ^ uni_front

# ---------------- to print orientation ----------------
def to_tm(m):
    me = m.to_mesh()
    V = np.asarray(me.vert_properties)[:, :3].astype(np.float64)
    F = np.asarray(me.tri_verts).astype(np.int64)
    mp = np.arange(len(V))
    mf, mt = np.asarray(me.merge_from_vert), np.asarray(me.merge_to_vert)
    if len(mf): mp[mf] = mt
    tm = trimesh.Trimesh(V, mp[F], process=False)
    tm.remove_unreferenced_vertices(); return tm
def placeA(m): return m.translate([0,0,T])                       # face on plate, split plane up
def placeB(m): return m.rotate([0,180,0]).translate([0,0,T])      # flip so its face is on plate

import sys
for n in ["stud","heart","cutter","A","B","uni_front","neck"]: print(n, globals()[n].volume(), globals()[n].status())
out = {
 'staf': stick,
 'hart_A_basis': placeA(A_body), 'hart_A_eenhoorn': placeA(A_uni),
 'hart_B_basis': placeB(B_body).translate([80,0,0]), 'hart_B_eenhoorn': placeB(B_uni).translate([80,0,0]),
}
for k, m in out.items():
    tm = to_tm(m)
    print(k, m.status(), 'watertight', tm.is_watertight, 'open edges', len(trimesh.grouping.group_rows(tm.edges_sorted, require_count=1)), 'vol %.1f' % tm.volume, 'bounds', np.round(tm.bounds,2).tolist())
    tm.export(f'{k}.stl')
# 3MF per heart half: one object with 2 parts (base + unicorn) -> assign filament per part
import zipfile
def mesh_xml(oid, name, tm):
    v = "".join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a,b,c in tm.vertices)
    t = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a,b,c in tm.faces)
    return f'<object id="{oid}" name="{name}" type="model"><mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>'
def write_3mf(fn, parts, name):
    objs = "".join(mesh_xml(i+1, n, tm) for i,(n,tm) in enumerate(parts))
    comp = "".join(f'<component objectid="{i+1}"/>' for i in range(len(parts)))
    pid = len(parts)+1
    model = ('<?xml version="1.0" encoding="UTF-8"?><model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"><resources>'
             + objs + f'<object id="{pid}" name="{name}" type="model"><components>{comp}</components></object>'
             f'</resources><build><item objectid="{pid}"/></build></model>')
    with zipfile.ZipFile(fn, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr('3D/3dmodel.model', model)
for h in 'AB':
    write_3mf(f'hart_{h}.3mf', [(f'hart_{h}_basis', to_tm(out[f'hart_{h}_basis'])),
                               (f'hart_{h}_eenhoorn', to_tm(out[f'hart_{h}_eenhoorn']))], f'hart_{h}')
write_3mf('staf.3mf', [('staf', to_tm(stick))], 'staf')

# ---------------- checks + previews ----------------
H_asm = (A_body + A_uni + B_body + B_uni).rotate([90,0,0]).translate([0,0,LS])
print('stick/heart interference volume:', (stick ^ H_asm).volume())
print('A/B pin interference (should be small ring):', ((A) ^ (B)).volume())
asm = stick + H_asm
print('assembled length:', asm.bounding_box())
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
def draw(ax, parts, elev, azim):
    allv=[]
    for m, col in parts:
        tm = to_tm(m)
        if len(tm.faces) > 60000: tm = tm  # fine
        pc = Poly3DCollection(tm.vertices[tm.faces], facecolors=col, edgecolors=col, shade=True,
                              lightsource=matplotlib.colors.LightSource(azdeg=225, altdeg=45))
        ax.add_collection3d(pc); allv.append(tm.vertices)
    v=np.vstack(allv); c=(v.max(0)+v.min(0))/2; r=(v.max(0)-v.min(0)).max()/2
    ax.set_xlim(c[0]-r,c[0]+r); ax.set_ylim(c[1]-r,c[1]+r); ax.set_zlim(c[2]-r,c[2]+r)
    ax.view_init(elev, azim); ax.set_box_aspect((1,1,1)); ax.axis('off')
def sec2d(m, normal, origin):
    tm = to_tm(m); sec = tm.section(normal, origin)
    return [] if sec is None else sec.to_2D(to_2D=np.eye(4))[0].polygons_full if normal==[0,0,1] else sec
fig, axs = plt.subplots(1, 3, figsize=(15,8), dpi=110, gridspec_kw=dict(width_ratios=[1,1,1.3]))
# (1) front view: stick profile + heart face B
ax = axs[0]
pr = np.array(prof); ax.fill(np.r_[pr[:,0], -pr[::-1,0]], np.r_[pr[:,1], pr[::-1,1]], '#f2c14e', ec='#8a6d1d', lw=.6)
for part, col in (('basis','#f06292'), ('eenhoorn','#ffffff')):
    m = trimesh.load(f'hart_B_{part}.stl'); m.apply_translation([-80,0,0])
    for poly in m.section([0,0,1],[0,0,0.1]).to_2D(to_2D=np.eye(4))[0].polygons_full:
        x, y = poly.exterior.xy; ax.fill(-np.array(x), np.array(y)+LS, col, ec='#555', lw=.4)
        for h in poly.interiors:
            x, y = h.xy; ax.fill(-np.array(x), np.array(y)+LS, '#f06292' if part=='eenhoorn' else '#ffffff', lw=0)
ax.annotate('', (45, 0), (45, 200), arrowprops=dict(arrowstyle='<->')); ax.text(47, 100, '200 mm', rotation=90, va='center')
ax.set_aspect(1); ax.set_xlim(-45, 55); ax.axis('off'); ax.set_title('Vooraanzicht in elkaar')
# (2) cross-section through the axis (side view): stud in socket
ax = axs[1]
for m, col in ((stick.rotate([0,0,105]), '#f2c14e'), (A_body.rotate([90,0,0]).translate([0,0,LS]), '#e05080'), (B_body.rotate([90,0,0]).translate([0,0,LS]), '#f48fb1')):
    sl = m.rotate([0,-90,0]).slice(0.05)    # plane x=0.05 -> new xy = (thickness, height)
    for p in sl.to_polygons():
        p = np.asarray(p); ax.fill(-p[:,1]*0 + p[:,0]*0 + p[:,1] if False else p[:,1], p[:,0], col, ec='#333', lw=.4) if False else None
    from shapely.geometry import Polygon
    polys = [Polygon(np.asarray(p)*[np.sign(np.mean(np.asarray(p)[:,0])) or 1, 1]) for p in sl.to_polygons()]
    big = max(polys, key=lambda q: q.area); ccw_out = big.exterior.is_ccw
    for pg in polys:
        if pg.area > 0 and pg.exterior.is_ccw == ccw_out:
            x, y = pg.exterior.xy; ax.fill(np.array(y), np.array(x), col, ec='#333', lw=.4)
    for pg in polys:
        if pg.area > 0 and pg.exterior.is_ccw != ccw_out:
            x, y = pg.exterior.xy; ax.fill(np.array(y), np.array(x), 'w', ec='#333', lw=.4)
ax.set_aspect(1); ax.set_ylim(LS-25, LS+35); ax.set_xlim(-30, 30); ax.set_title('Doorsnede schroefverbinding\n(staf geel, hart A/B roze)')
# (3) inner faces of the halves
ax = fig.add_subplot(133, projection='3d'); axs[2].axis('off')
pa = placeA(A_body); pb = placeB(B_body).translate([80,0,0])
draw(ax, [(pa,'#f06292'),(pb,'#f48fb1')], 55, -60); ax.set_title('Binnenkant hartdelen (A: klikpennen, B: gaten)')
plt.tight_layout(); plt.savefig('preview.png')
# 2D view of each outer face as seen from outside (plate side seen from below -> mirror X)
fig, axs = plt.subplots(1, 2, figsize=(10,6), dpi=110)
for ax, h in zip(axs, 'AB'):
    for part, col in (('basis','#f06292'), ('eenhoorn','#ffffff')):
        m = trimesh.load(f'hart_{h}_{part}.stl'); sec = m.section([0,0,1],[0,0,0.1])
        for poly in sec.to_2D(to_2D=np.eye(4))[0].polygons_full:
            x, y = poly.exterior.xy; ax.fill(-np.array(x), y, col, ec='#555', lw=0.4)
            for hole in poly.interiors:
                x, y = hole.xy; ax.fill(-np.array(x), y, '#333' if part=='basis' else '#f06292', ec='#555', lw=0.4)
    ax.set_aspect(1); ax.set_facecolor('#333'); ax.set_title(f'Hart {h}: buitenkant (1e laag, van buitenaf gezien)')
plt.tight_layout(); plt.savefig('preview_gezichten.png')
