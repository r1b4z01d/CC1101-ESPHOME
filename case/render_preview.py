import sys
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np, trimesh, cadquery as cq
from cadquery import exporters
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import case as C
tmp = sys.argv[1]
def mesh(shape, n):
    f=f"{tmp}/{n}.stl"; exporters.export(shape, f, tolerance=0.05, angularTolerance=0.2); return trimesh.load(f)
H=16.0
body, lid = C.make_body(H), C.make_lid(H); e, c = C.mock_boards()
lid_up = lid.translate((0,0,22))
lid_flip = lid.rotate((0,0,0),(1,0,0),180).translate((0,0,H+C.LID_T))
light = np.array([0.3,-0.5,0.8]); light/=np.linalg.norm(light)
def draw(ax, items, elev, azim, title):
    allv=[]; T=[]; F=[]
    for m,col,alpha in items:
        tri=m.vertices[m.faces]; sh=0.45+0.55*np.abs(m.face_normals@light)
        fc=np.clip(np.outer(sh,matplotlib.colors.to_rgb(col)),0,1)
        T.append(tri); F.append(fc); allv.append(m.vertices)
    ax.add_collection3d(Poly3DCollection(np.vstack(T),facecolors=np.vstack(F),edgecolors="none"))
    v=np.vstack(allv); mn,mx=v.min(0),v.max(0); ctr=(mn+mx)/2; r=(mx-mn).max()/2*0.62
    ax.set_xlim(ctr[0]-r,ctr[0]+r); ax.set_ylim(ctr[1]-r,ctr[1]+r); ax.set_zlim(ctr[2]-r,ctr[2]+r)
    ax.set_box_aspect((1,1,1)); ax.view_init(elev=elev,azim=azim); ax.set_axis_off(); ax.set_title(title,fontsize=13,y=0.93)
mb,ml,mlf,me,mc = mesh(body,"b"),mesh(lid_up,"l"),mesh(lid_flip,"lf"),mesh(e,"e"),mesh(c,"c")
fig=plt.figure(figsize=(15,10),dpi=130)
draw(fig.add_subplot(221,projection="3d"),[(mb,"#9aa7b5",1),(me,"#1d5fa8",1),(mc,"#2e9e4f",1)],48,-62,"Body with boards (USB-C end near, SMA end far)")
draw(fig.add_subplot(222,projection="3d"),[(mb,"#9aa7b5",1),(me,"#1d5fa8",1),(mc,"#2e9e4f",1)],40,118,"From the SMA / antenna end")
draw(fig.add_subplot(223,projection="3d"),[(mb,"#9aa7b5",1),(me,"#1d5fa8",1),(mc,"#2e9e4f",1),(ml,"#d9822b",1)],25,-62,"Lid lifted")
draw(fig.add_subplot(224,projection="3d"),[(mlf,"#d9822b",1)],50,-62,"Lid underside (print orientation)")
plt.subplots_adjust(0,0,1,1,0,0); fig.savefig(HERE + "/preview.png")
