# Recorta as partes decorativas da referência nova (4 telas) e apaga os textos por cima.
import sys,cv2,numpy as np
src=sys.argv[1];out=sys.argv[2]
im=cv2.imread(src);S=1.266
O={'p1':(113,433),'p2':(477,433),'p3':(113,993),'p4':(477,993)}
def crop(p,x0,y0,x1,y1,holes=(),name=None,z=2):
  ox,oy=O[p][0]*S,O[p][1]*S
  X0,Y0,X1,Y1=[int(round(v)) for v in (ox+x0/2,oy+y0/2,ox+x1/2,oy+y1/2)]
  c=im[Y0:Y1,X0:X1].copy()
  c=cv2.resize(c,(c.shape[1]*z,c.shape[0]*z),interpolation=cv2.INTER_LANCZOS4)
  if holes:
    # só os pixels claros (as letras) dentro de cada retângulo, um pouco engordados
    g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY);m=np.zeros(c.shape[:2],np.uint8)
    for (a,b,cc,d) in holes:
      ya,yb,xa,xb=max(0,(b-y0)*z//2),(d-y0)*z//2,max(0,(a-x0)*z//2),(cc-x0)*z//2
      loc=g[ya:yb,xa:xb];thr=np.median(loc)+28
      m[ya:yb,xa:xb]=(loc>thr).astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((7,7),np.uint8))
    c=cv2.inpaint(c,m,7,cv2.INPAINT_TELEA)
  cv2.imwrite(f'{out}/{name}.webp',c,[cv2.IMWRITE_WEBP_QUALITY,90]);print(name,c.shape[1],c.shape[0])
crop('p1',24,118,820,540,[(50,106,385,158),(535,96,812,182),(170,325,680,535)],'heroi')
crop('p2',500,184,826,346,[],'castelo')
crop('p3',282,100,600,224,[],'arco')
crop('p4',24,92,822,362,[],'medalha')
crop('p1',262,1096,592,1170,[],'flor-cal')
