"""Cut 30 mm snap-test coupons (one per raceway leg) from the raceway print files and lay them in print position. Rejected: cutting by hand in the slicer every time the raceway changes."""
import trimesh, numpy as np, os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","cad","out")+"/"  # reads the 3 raceway 3MFs, writes launch-raceway-coupon.3mf
def objs(f):
    sc=trimesh.load(OUT+f+".3mf",force="scene"); d={}
    for node in sc.graph.nodes_geometry:
        T,g=sc.graph[node]; m=sc.geometry[g].copy(); m.apply_transform(T); d[g]=m
    return d
A={**objs("launch-raceway"),**objs("launch-cover-gantry"),**objs("launch-cover-deck")}
def clip(m,lo,hi):
    box=trimesh.creation.box(bounds=[lo,hi])
    r=trimesh.boolean.intersection([m,box],engine="manifold")
    return r if (r is not None and len(r.faces)) else None
# Print orientation: the channel's flat top (Fusion y 80) on the bed, opening up;
# covers flat inner face down, ribs and bands up. (x,y,z) -> (x, z, -y), det +1.
R=np.eye(4); R[:3,:3]=[[1,0,0],[0,0,1],[0,-1,0]]
coupons={
 # leg 1: 30 mm round band 1 (z -86..-82)
 "L1":(["RacewayChannel","BlkBand1Out","BlkBand1In"],["CoverGantry","BlkBand1Cover"],
       [-130,60,-99],[-100,90,-69]),
 # leg 2 (thin 0.9 deck-side wall at the groove): 30 mm round band 4 (x -90..-86)
 "L2":(["RacewayChannel","BlkBand4Out","BlkBand4In"],["CoverDeck","BlkBand4Cover"],
       [-103,60,-25],[-73,90,0]),
}
scene=trimesh.Scene(); rows=[]; xoff=0
for key,(chan,cov,lo,hi) in coupons.items():
    for part,names in (("channel",chan),("cover",cov)):
        pieces=[]
        for n in names:
            c=clip(A[n],lo,hi)
            if c is None: print("EMPTY",key,n); continue
            c.apply_transform(R); pieces.append((n,c))
        b=np.array([p.bounds for _,p in pieces]); mn=b[:,0].min(0); mx=b[:,1].max(0)
        sh=np.array([xoff-mn[0], -(mn[1]+mx[1])/2, -mn[2]])
        for n,p in pieces:
            p.apply_translation(sh)
            nm=f"{key}-{part}-{n}"
            scene.add_geometry(p,geom_name=nm,node_name=nm)
            rows.append((nm,p.volume,p.is_watertight,p.bounds.round(2).tolist()))
        xoff+= (mx[0]-mn[0])+6
for r in rows: print(f"{r[0]:32s} {r[1]:8.2f} wt={r[2]} {r[3]}")
scene.export(OUT+"launch-raceway-coupon.3mf")
print("written")
