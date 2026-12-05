import cv2,numpy as np
U='/root/.claude/uploads/a857c462-eca5-59b8-9ca5-1dcd658d32ad/'
O='/home/user/Study-japanese/organizador-mudanca/img/'
A=cv2.imread(U+'4cbd4ed6-image.png');L=cv2.imread(U+'8722497d-image.png')
def lum(im):return cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(int)
def inpaint(im,boxes,cond,dil=4,r=5):
    m=np.zeros(im.shape[:2],np.uint8)
    for (x0,y0,x1,y1) in boxes:
        sub=im[y0:y1,x0:x1];m[y0:y1,x0:x1]|=cond(sub).astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((dil*2+1,dil*2+1),np.uint8))
    return cv2.inpaint(im,m,r,cv2.INPAINT_TELEA)
def ink(sub):  # dark text, pink/red text, purple bars/dots, gold-brown outlines
    b,g,r=[sub[...,i].astype(int) for i in range(3)];l=(b+g+r)/3
    return (l<175)|((r-g)>40)|((b-g)>25)
def bright(sub):
    b,g,r=[sub[...,i].astype(int) for i in range(3)];l=(b+g+r)/3
    return (l>120)|((r-b)>40)
def alpha_out(im,seeds,tol=14):
    h,w=im.shape[:2];mask=np.zeros((h+2,w+2),np.uint8)
    for s in seeds:
        cv2.floodFill(im.copy(),mask,s,0,(tol,)*3,(tol,)*3,cv2.FLOODFILL_MASK_ONLY|(255<<8)|4)
    a=255-mask[1:-1,1:-1];a=cv2.GaussianBlur(a,(3,3),0)
    return np.dstack([im,a])
def save(name,im,q=86):
    cv2.imwrite(O+name,im,[cv2.IMWRITE_WEBP_QUALITY,q])
# 1) topo: céu + arco + dragões + cartão principal (sem textos)
t=A[95:765].copy()
t=inpaint(t,[(30,5,880-30,75)],bright,dil=5)              # ícones do cabeçalho do app
t=inpaint(t,[(130,420-95,725,500-95),(100,500-95,752,672-95)],ink,dil=3)
save('topo.webp',t)
# fundo do cabeçalho (céu sem arco) para telas largas: faixa à esquerda espelhada
# 2) cartão do calendário (3 fatias)
c=A[762:1368].copy()
c=inpaint(c,[(72,800-762,780,1300-762)],ink,dil=3)
c=inpaint(c,[(90,815-762,765,1290-762)],lambda s:np.ones(s.shape[:2],bool),dil=1,r=12)
c=alpha_out(c,[(2,2),(849,2),(2,603),(849,603),(2,300),(849,300)])
save('mes-topo.webp',c[:250]);save('mes-meio.webp',c[330:334]);save('mes-base.webp',c[420:])
# 3) cartão genérico (Tempo na semana)
k=A[1380:1628].copy()
k=inpaint(k,[(100,1425-1380,760,1590-1380)],lambda s:np.ones(s.shape[:2],bool),dil=1,r=12)
k=alpha_out(k,[(2,2),(849,2),(2,245),(849,245),(2,120),(849,120)])
save('card-topo.webp',k[:105]);save('card-meio.webp',k[120:124]);save('card-base.webp',k[140:])
# 4) lista: topo com arco (sem "Lista")
lt=L[95:470].copy()
lt=inpaint(lt,[(30,5,822,75)],bright,dil=5)
lt=inpaint(lt,[(330,350-95,520,432-95)],ink,dil=4)
save('lista-topo.webp',lt)
lb=L[1468:1572].copy();lb=alpha_out(lb,[(2,100),(849,100),(2,60),(849,60)])
save('lista-base.webp',lb)
# meio da lista: só as bordas externas + pergaminho
row=L[1000:1004].copy();par=np.median(L[452:462,380:470].reshape(-1,3),axis=0).astype(np.uint8)
row[:,46:806]=par;r2=L[466:470];row[:,:22]=r2[:,:22];row[:,830:]=r2[:,830:];save('lista-meio.webp',row)
# 5) dragões da barra (fundo da barra sem ícones)
nv=A[1662:1846].copy()
bd={'cancelar':(293,1720),'comprar':(632,1716),'organizar':(797,1716)}
for n,(cx,cy) in bd.items():
    m=np.zeros(A.shape[:2],np.uint8);cv2.circle(m,(cx,cy),22,255,-1);A=cv2.inpaint(A,m,6,cv2.INPAINT_TELEA)
nv=A[1662:1846].copy()
xs=[(30,150),(195,320),(370,490),(530,660),(690,820)];nm=['semana','cancelar','vender','comprar','organizar']
for (x0,x1),n in zip(xs,nm):
    d=nv[1690-1662:1780-1662,x0:x1].copy()
    pass
    save('dr-'+n+'.webp',d,92)
save('barra-topo.webp',alpha_out(A[1655:1700].copy(),[(2,2),(849,2),(200,2),(650,2)],tol=10));save('barra-base.webp',A[1815:1846])
# 6) caixinhas e flor do grupo
for n,(x0,y0) in {'ck':(86,645),'ckok':(86,940)}.items():
    cv2.imwrite(O+n+'.png',alpha_out(L[y0:y0+52,x0:x0+52].copy(),[(1,1),(50,1),(1,50),(50,50)],tol=18))
f=L[552:650,22:118].copy();b,g,r=[f[...,i].astype(int) for i in range(3)];l=(b+g+r)/3
a=np.where((l>190)|(((r-b)>45)&(l>150)),0,255).astype(np.uint8);a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));a=cv2.GaussianBlur(a,(3,3),0)
cv2.imwrite(O+'flor.png',np.dstack([f,a]))
print('ok')
