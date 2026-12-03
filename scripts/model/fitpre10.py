exec(open('fitpre2.py').read().split("pool=sorted")[0])
import openpyxl,os
sh=openpyxl.load_workbook(A+'220fa832-fantasy_100_kadro_simulasyon_2.xlsx',data_only=True)['9-Cat Sıralaması']
GP={nm(r[2]):r[5] for r in sh.iter_rows(min_row=5,values_only=True) if r[2] and isinstance(r[24],(int,float))}
names=list(L);pool=sorted(names,key=lambda n:-(L[n]['pts']+L[n]['reb']+L[n]['ast']))[:156]
mfg=sum(L[n]['fm'] for n in pool)/sum(L[n]['fa'] for n in pool);mft=sum(L[n]['tm'] for n in pool)/sum(L[n]['ta'] for n in pool)
FF=[lambda x:x['pts'],lambda x:x['reb'],lambda x:x['ast'],lambda x:x['st'],lambda x:x['blk'],lambda x:x['t3'],lambda x:-x['to'],lambda x:x['fm']-mfg*x['fa'],lambda x:x['tm']-mft*x['ta']]
M=[(np.mean([g(L[n]) for n in pool]),np.std([g(L[n]) for n in pool])) for g in FF]
W=np.array([1,1.1,1.0,1,1.2,1,0.9,1,1])
LZ={n:np.clip([(g(L[n])-m)/s for g,(m,s) in zip(FF,M)],-3,3)*W for n in names}
PJc={n:np.clip(v,-3,3)*W for n,v in PJ.items()}
T={}
for n in set(Y16)|set(DRn):
  v=[x for x in (DRn.get(n),Y16.get(n)) if x is not None]
  if v and (n in PJc or n in LZ):T[n]=float(np.mean(v))
N=sorted(T);y=np.array([T[n] for n in N]);cap=float(os.environ.get('CAP',max(y)))
CL=np.array([LZ.get(n,[np.nan]*9) for n in N]);CP=np.array([PJc.get(n,[np.nan]*9) for n in N])
gp=np.array([GP.get(n,np.nan) for n in N]);gp=np.where(np.isnan(gp),np.nanmedian(gp),gp);sag=np.array([SAG.get(n,0) for n in N])
def zs(C,x):
  s=np.nansum(C,1);w=np.nanmin(C,1);s=s-(1-x)*np.minimum(0,w);s[np.all(np.isnan(C),1)]=np.nan;return s
A_=0.4
def pred(th):
  r,k,p,gam,sh_,x=th
  cl=zs(CL,x);cp=zs(CP,x)
  Z=np.where(np.isnan(cl),cp,np.where(np.isnan(cp),cl,A_*cl+(1-A_)*cp));Z=np.nan_to_num(Z,nan=-5)
  return np.minimum((1+k*(np.maximum(0,Z-r)*(gp/70)**gam)**p)*(1+sh_*sag),cap)
r=least_squares(lambda th:pred(th)-y,[-1.5,4,1.3,0.3,2.4,0.0],bounds=([-10,1e-3,0.3,0,0,0],[5,60,3,3,6,1]));e=pred(r.x)-y
print('MAE %.1f R2 %.2f'%(np.mean(np.abs(e)),1-np.sum(e**2)/np.sum((y-y.mean())**2)),'yedek=%.2f k=%.2f p=%.2f mac=%.2f saglikx=%.2f enkotu=%.2f'%tuple(r.x))
R=dict(zip(N,pred(r.x)))
for n in ['nikola jokic','victor wembanyama','shai gilgeous-alexander','luka doncic','giannis antetokounmpo','cade cunningham','anthony edwards','jayson tatum','cooper flagg','kawhi leonard','anthony davis','kyrie irving','trae young']:print(n,round(T[n]),round(R[n]))
json.dump(dict(th=list(r.x),W=list(W),rows=[(n,T[n],float(R[n])) for n in N]),open('fitpre10.json','w'))
