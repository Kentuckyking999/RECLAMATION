"""Generate tileable, original four-tone BDU fabric albedo for each kit."""
from kits import ROOT, styles
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image
folder=ROOT/'materials'
folder.mkdir(exist_ok=True)
n=1024
y,x=np.mgrid[:n,:n].astype('float32')/n
rng=np.random.default_rng(4201)
def noise(h,w,u=y,v=x):
    return map_coordinates(rng.normal(size=(h,w)),[u*h,v*w],order=3,mode='grid-wrap')
u=y+.027*noise(10,7)+.004*noise(32,28)
v=x+.047*noise(11,9)+.005*noise(31,23)
base=noise(10,6,u,v)+.42*noise(22,16,u,v)+.11*noise(45,33,u,v)
patch=noise(12,8,u,v)+.29*noise(27,18,u,v)
slash=noise(19,7,u,v)+.28*noise(33,13,u,v)
idx=np.where(slash>1.05,3,np.where(patch>.52,2,np.where(base>.0,1,0)))
weave=1+.033*np.cos(2*np.pi*256*x)*np.sin(2*np.pi*256*y)+.02*np.sin(2*np.pi*176*(x+y))+.019*rng.normal(size=x.shape)
for code,(_,_,_,_,colors) in styles.items():
    rgb=np.array([list(bytes.fromhex(c)) for c in colors])[idx]
    result=np.clip(np.rint(rgb*weave[...,None]),0,255).astype('uint8')
    Image.fromarray(result).save(folder/('BDU_'+code+'.png'))
