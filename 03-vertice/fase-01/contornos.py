"""Compara a máscara do render com a prancha aprovada abaixo da gola. Não grava as imagens de entrada."""
from PIL import Image
import numpy as np,sys
from pathlib import Path
r=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
assert r.shape==(1024,1536,3)
for view,x in [('Frente',320),('Perfil',768),('Costas',1214)]:
 a=r[160:986,x-225:x+225]
 ref=(a.mean(2)<152)|(np.ptp(a,axis=2)>36)
 im=np.asarray(Image.open(Path(__file__).with_name(view+'.png')).convert('RGBA'))[:,:,3]
 scale=im.shape[0]*1.82/1960
 ix=np.floor(im.shape[1]/2+np.arange(-225,225)*scale).astype(int)
 iy=np.floor(im.shape[0]/2+(np.arange(160,986)-504)*scale).astype(int)
 mask=im[iy[:,None],ix]>127
 print(view, 'IoU %.2f%%'%(100*(ref&mask).sum()/(ref|mask).sum()),'área relativa %.3f'%(mask.sum()/ref.sum()))
