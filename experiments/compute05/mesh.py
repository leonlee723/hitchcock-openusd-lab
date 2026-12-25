"""Independent checks on a bounded little-endian quad buffer, no USD or Exec."""
from collections import Counter
import math
from pathlib import Path
import struct
from common import check


def decode(path: Path, width: float, height: float, level: int):
    raw=path.read_bytes()
    check(1<=level<=6 and len(raw)>=8,"header")
    side=2**level
    n,m=struct.unpack_from("<ii",raw)
    check(n==(side+1)**2 and m==4*side**2 and len(raw)==8+12*n+4*m,"layout")
    pts=list(struct.iter_unpack("<fff",raw[8:8+12*n]))
    ids=list(struct.unpack_from(f"<{m}i",raw,8+12*n))
    check(all(math.isfinite(x+y) and z==0 for x,y,z in pts),"coordinates")
    check(set(ids)==set(range(n)),"indices")
    edges=Counter()
    area=0.
    for j in range(0,m,4):
        q=ids[j:j+4]
        check(len(set(q))==4,"unique")
        for i,k in zip(q,q[1:]+q[:1]):
            edges[min(i,k),max(i,k)]+=1
        a,b,c,d=[pts[i] for i in q]
        for u,v in [(b,c),(c,d)]:
            z=(u[0]-a[0])*(v[1]-a[1])-(u[1]-a[1])*(v[0]-a[0])
            check(z>0,"winding and +Z normals")
            area+=z/2
    boundary=sum(count==1 for count in edges.values())
    check(boundary==4*side and max(edges.values())==2,"boundary")
    corner=1-sum(4.**-i for i in range(1,level+1))
    extent=1-sum(4.**-i for i in range(2,level+1))
    for i,size in enumerate((width,height)):
        axis=[p[i] for p in pts]
        check(abs(pts[0][i]+corner*size/2)<1e-6 and
              abs(min(axis)+extent*size/2)<1e-6 and abs(max(axis)-extent*size/2)<1e-6,"analytic bounds")
    check(0<area<width*height,"area")
    return pts,ids,dict(area=area,boundary=boundary,points=n,quads=m//4,first=list(pts[0]))
