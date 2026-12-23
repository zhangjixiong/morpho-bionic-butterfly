"""Export watertight triangular parts for interactive inspection in Blender. Same silhouette as STEP."""
from geom import *

def blend_data():
    items=[]
    for part in design():
        part.bev=0.;arr=rings2model(part);vv=arr[:,:3].copy().reshape(-1,3,3);normal=arr[:,3:6].reshape(-1,3,3).mean(axis=1)
        cr=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]);idx=(cr*normal).sum(-1)<0;vv[idx]=vv[idx,::-1]
        vv,tri=np.unique(vv.reshape(-1,3),axis=0,return_inverse=True);tri=tri.reshape(-1,3)
        items.append(dict(label=part.name,body=part.group,material=part.mat,shift=list(part.shift),verts=vv.tolist(),faces=tri.tolist()))
    (TMP/'parts.json').write_text(json.dumps(items,separators=(',',':')))
if __name__=='__main__':blend_data()
