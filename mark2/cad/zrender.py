import numpy as np
from PIL import Image
def render(items, W=900, H=900, az=-35, el=22, out='r.png', pad=0.06, bg=(255,255,255)):
    # items: list of (manifold, rgb)
    tris=[];cols=[]
    for m,c in items:
        me=m.to_mesh(); V=me.vert_properties[:,:3]; T=me.tri_verts
        tris.append(V[T]); cols.append(np.repeat(np.array(c,float)[None],len(T),0))
    tri=np.concatenate(tris); col=np.concatenate(cols)
    a,e=np.radians(az),np.radians(el)
    Rz=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    Rx=np.array([[1,0,0],[0,np.cos(e),-np.sin(e)],[0,np.sin(e),np.cos(e)]])
    # view: rotate world so camera looks along +y
    R=Rx@Rz
    P=tri@R.T   # x right, y depth (into screen), z up
    n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
    L=np.array([-0.4,-0.7,0.6]); L/=np.linalg.norm(L)
    shade=0.35+0.65*np.abs(n@L)
    allp=P.reshape(-1,3); mn=allp.min(0); mx=allp.max(0)
    span=max(mx[0]-mn[0],mx[2]-mn[2])*(1+2*pad)
    cx=(mx[0]+mn[0])/2; cz=(mx[2]+mn[2])/2
    sx=(P[...,0]-cx)/span*W+W/2; sy=H/2-(P[...,2]-cz)/span*W; d=P[...,1]
    zb=np.full((H,W),np.inf); img=np.zeros((H,W,3)); img[:]=bg
    for i in range(len(P)):
        x=sx[i];y=sy[i];z=d[i]
        x0=max(int(np.floor(x.min())),0);x1=min(int(np.ceil(x.max())),W-1)
        y0=max(int(np.floor(y.min())),0);y1=min(int(np.ceil(y.max())),H-1)
        if x0>x1 or y0>y1: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+0.5,np.arange(y0,y1+1)+0.5)
        den=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
        if abs(den)<1e-9: continue
        w0=((y[1]-y[2])*(X-x[2])+(x[2]-x[1])*(Y-y[2]))/den
        w1=((y[2]-y[0])*(X-x[2])+(x[0]-x[2])*(Y-y[2]))/den
        w2=1-w0-w1
        msk=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)
        if not msk.any(): continue
        Z=w0*z[0]+w1*z[1]+w2*z[2]
        sub=zb[y0:y1+1,x0:x1+1]
        upd=msk&(Z<sub)
        sub[upd]=Z[upd]
        img[y0:y1+1,x0:x1+1][upd]=col[i]*shade[i]
    Image.fromarray(np.clip(img,0,255).astype(np.uint8)).save(out)
