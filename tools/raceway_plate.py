"""Whole raceway (channel + both covers, with their black parts) laid flat for printing: writes launch-raceway-plate.3mf (geometry only; the Bambu print project with filaments set is launch-raceway-plate-h2d.3mf). Rejected: arranging the three exports by hand in the slicer, which loses the band positions if the parts are imported as separate objects. Needs trimesh + manifold3d."""
import trimesh, numpy as np, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","cad","out")+"/"
def objs(f):
    sc=trimesh.load(OUT+f+".3mf",force="scene"); d=[]
    for node in sc.graph.nodes_geometry:
        T,g=sc.graph[node]; m=sc.geometry[g].copy(); m.apply_transform(T); d.append((g,m))
    return d
R=np.eye(4); R[:3,:3]=[[1,0,0],[0,0,1],[0,-1,0]]
scene=trimesh.Scene(); xoff=0
for f in ["launch-raceway","launch-cover-gantry","launch-cover-deck"]:
    ps=objs(f)
    for _,m in ps: m.apply_transform(R)
    b=np.array([m.bounds for _,m in ps]); mn=b[:,0].min(0); mx=b[:,1].max(0)
    sh=np.array([xoff-mn[0], -mn[1], -mn[2]])
    for n,m in ps:
        m.apply_translation(sh); scene.add_geometry(m,geom_name=n,node_name=n)
    print(f, "footprint", (mx-mn).round(1))
    xoff+=(mx[0]-mn[0])+8
b=scene.bounds; print("plate", b.round(1))
scene.export(OUT+"launch-raceway-plate.3mf")
