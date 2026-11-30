import sys, glob
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cadquery as cq, trimesh
from cadquery import exporters
import case as C
out = sys.argv[1]
def vol(a, b):
    try: return a.intersect(b).val().Volume()
    except Exception as ex: return 0.0
for name, H in (("slim",16.0),("tall",30.0)):
    body, lid = C.make_body(H), C.make_lid(H)
    e, c = C.mock_boards()
    print(name, "solids body/lid:", body.solids().size(), lid.solids().size(),
          "| body∩esp %.3f body∩cc %.3f lid∩esp %.3f lid∩cc %.3f body∩lid %.3f" % (vol(body,e),vol(body,c),vol(lid,e),vol(lid,c),vol(body,lid)))
    bb = body.val().BoundingBox(); print("  outer size %.1f x %.1f x %.1f (with lid +%.1f)" % (bb.xlen,bb.ylen,bb.zlen,C.LID_T))
for f in sorted(glob.glob(HERE + "/*.stl")):
    m = trimesh.load(f); print(f.split("/")[-1], "watertight", m.is_watertight, "bodies", m.body_count, "extents", m.extents.round(1))
for f in sorted(glob.glob(HERE + "/*.3mf")):
    m = trimesh.load(f); print(f.split("/")[-1], "geometries", len(m.geometry), "extents", m.extents.round(1))
# previews
H=16.0
body, lid = C.make_body(H), C.make_lid(H)
e, c = C.mock_boards()
opt = dict(width=900, height=620, showAxes=False, strokeWidth=0.25, showHidden=False)
asm = cq.Workplane("XY").add(body.vals()).add(e.vals()).add(c.vals())
exporters.export(asm, out+"/p1.svg", opt={**opt, "projectionDir": (-0.6,-1,0.9)})
exporters.export(asm, out+"/p2.svg", opt={**opt, "projectionDir": (0.8,-1,0.9)})
lidu = lid.rotate((0,0,0),(1,0,0),180)
exporters.export(lidu, out+"/p3.svg", opt={**opt, "projectionDir": (-0.6,-1,0.9)})
closed = cq.Workplane("XY").add(body.vals()).add(lid.vals()).add(c.vals())
exporters.export(closed, out+"/p4.svg", opt={**opt, "projectionDir": (0.8,-1,0.7)})
