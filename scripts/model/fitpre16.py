exec(open('fitpre10.py').read().split("W=np.array")[0])
SAG['giannis antetokounmpo']=0.0
RZL={n:np.array([(g(L[n])-m)/s for g,(m,s) in zip(FF,M)]) for n in names};RPJ={n:np.array(v) for n,v in PJ.items()}
T={}
for n in set(Y16)|set(DRn):
  v=[x for x in (DRn.get(n),Y16.get(n)) if x is not None]
  if v and (n in RPJ or n in RZL):T[n]=float(np.mean(v))
N=sorted(T);y=np.array([T[n] for n in N])
gp=np.array([GP.get(n,np.nan) for n in N]);gp=np.where(np.isnan(gp),np.nanmedian(gp),gp);sag=np.array([SAG.get(n,0) for n in N])
B=np.array([1,1.1,1,1,1.2,1,0.9,1,1]);NEG=-2.0
tr=lambda z:np.clip(z,NEG,None)+0.5*np.maximum(0,z-2.5)
RL=np.array([tr(RZL[n]) if n in RZL else [np.nan]*9 for n in N]);RP_=np.array([tr(RPJ[n]) if n in RPJ else [np.nan]*9 for n in N])
def zs(C):
  s=np.nansum(C,1);w=np.nanmin(C,1);s=s-np.minimum(0,w);s[np.all(np.isnan(C),1)]=np.nan;return s
mask=[3,7,8]
def Zof(v):
  W=B.copy();W[mask]*=v;cl=zs(RL*W);cp=zs(RP_*W);return np.nan_to_num(np.where(np.isnan(cl),cp,np.where(np.isnan(cp),cl,0.4*cl+0.6*cp)),nan=-5)
def pred(th):
  Z=Zof(th[5]);return (1+th[1]*(1-np.exp(-np.maximum(0,Z-th[0])*(gp/70)**th[3]/th[2])))*(1+th[4]*sag)
r=least_squares(lambda th:pred(th)-y,[-0.2,130,13,0.3,2.1,0.62],bounds=([-10,10,0.5,0,0,0.2],[5,400,80,3,6,1.5]));e=pred(r.x)-y;R=dict(zip(N,pred(r.x)))
print('yedek=%.2f M=%.1f s=%.2f mac=%.2f saglikx=%.2f oynaklik=%.2f'%tuple(r.x),'MAE %.1f R2 %.2f'%(np.mean(np.abs(e)),1-np.sum(e**2)/np.sum((y-y.mean())**2)))
for n in ['nikola jokic','victor wembanyama','shai gilgeous-alexander','luka doncic','giannis antetokounmpo','cade cunningham','anthony edwards','jayson tatum','tyrese maxey','cooper flagg','kawhi leonard','anthony davis','kyrie irving','trae young']:print(n,round(T[n]),round(R[n]))
json.dump(dict(th=list(r.x),rows=[(n,T[n],float(R[n])) for n in N]),open('fitpre16.json','w'))
