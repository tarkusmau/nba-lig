import json,sys,unicodedata,numpy as np,openpyxl;sys.path.insert(0,'.')
from model import DR,f
from scipy.optimize import least_squares
RP='/tmp/claude-0/repo/';A='/mnt/user-data/attachments/e73c708b-457d-5225-b1a7-93ffcde79523/'
ALIAS={'n alexander-walker':'nickeil alexander-walker'}
def nm(s):
  s=''.join(c for c in unicodedata.normalize('NFD',s) if unicodedata.category(c)!='Mn').lower().replace('.','').replace(' jr','').replace(' iii','').replace(' ii','').strip()
  return ALIAS.get(s,s)
al=openpyxl.load_workbook(A+'d2601b1a-NBA_Fantasy_2026-27_Deger_Listesi.xlsx',data_only=True)['Ana Liste']
Y16={};ROL={};SAG={}
for r in al.iter_rows(min_row=5,values_only=True):
  if r[1] and isinstance(r[18],(int,float)):k=nm(r[1]);Y16[k]=r[18];ROL[k]=r[13] or 0;SAG[k]=r[14] or 0
sh=openpyxl.load_workbook(A+'220fa832-fantasy_100_kadro_simulasyon_2.xlsx',data_only=True)['9-Cat Sıralaması']
PJ={nm(r[2]):list(r[15:24]) for r in sh.iter_rows(min_row=5,values_only=True) if r[2] and isinstance(r[24],(int,float))}  # PTS REB AST STL BLK 3PM TO FG FT
DRn={nm(k):v for k,v in DR.items() if isinstance(v,(int,float))}
L={}
for p in json.load(open(RP+'players/gecen_sezon_ort.json'))['players']:
  g=f(p['GP*'])
  if g<5:continue
  fm,fa=[f(x) for x in str(p['FGM / A*']).split('/')];tm,ta=[f(x) for x in str(p['FTM / A*']).split('/')]
  L[nm(p['name'])]=dict(g=g,fm=fm,fa=fa,tm=tm,ta=ta,t3=f(p['3PTM']),pts=f(p['PTS']),reb=f(p['REB']),ast=f(p['AST']),st=f(p['ST']),blk=f(p['BLK']),to=f(p['TO']))
pool=sorted(L,key=lambda n:-L[n]['pts']-L[n]['reb'])[:250]
mfg=sum(L[n]['fm'] for n in pool)/sum(L[n]['fa'] for n in pool);mft=sum(L[n]['tm'] for n in pool)/sum(L[n]['ta'] for n in pool)
FF=[lambda x:x['pts'],lambda x:x['reb'],lambda x:x['ast'],lambda x:x['st'],lambda x:x['blk'],lambda x:x['t3'],lambda x:-x['to'],lambda x:x['fm']-mfg*x['fa'],lambda x:x['tm']-mft*x['ta']]
M=[(np.mean([g(L[n]) for n in pool]),np.std([g(L[n]) for n in pool])) for g in FF]
LZ={n:[(g(L[n])-m)/s for g,(m,s) in zip(FF,M)] for n in L}
T={}
for n in set(Y16)|set(DRn):
  v=[x for x in (DRn.get(n),Y16.get(n)) if x is not None]
  if v and (n in PJ or n in LZ):T[n]=float(np.mean(v))
N=sorted(T);y=np.array([T[n] for n in N])
cl=np.array([LZ.get(n,[np.nan]*9) for n in N]);cp=np.array([PJ.get(n,[np.nan]*9) for n in N])
gl=np.array([L[n]['g'] if n in L else 0 for n in N]);rol=np.array([ROL.get(n,0) for n in N]);sag=np.array([SAG.get(n,0) for n in N])
def pred(th,use=(1,1,1)):
  a,r,k,p,gam,b,sh_,sr=th
  vol=np.zeros(9);vol[0]=vol[2]=b*use[0]
  w=np.ones(9)+vol
  zl_=(cl@w)*(np.minimum(gl,82)/70)**gam;zp_=cp@w
  Z=np.where(np.isnan(zl_),zp_,np.where(np.isnan(zp_),zl_,a*zl_+(1-a)*zp_));Z=np.nan_to_num(Z,nan=-5)
  v=1+k*np.maximum(0,Z-r)**p
  v=v*(1+sh_*use[1]*sag)*(1+sr*use[2]*rol)
  return np.minimum(v,max(y))
def fit(use):
  lo=[0,-10,0.01,0.5,0,0,0,0];hi=[1,5,60,3,2,3,6,6]
  x0=[0.4,-2,6,0.9,1.4,0.3*use[0],1.0*use[1],1.0*use[2]]
  for i,u in zip((5,6,7),use):
    if not u:lo[i]=-1e-9;hi[i]=1e-9;x0[i]=0
  r=least_squares(lambda th:pred(th,use)-y,x0,bounds=(lo,hi));e=pred(r.x,use)-y
  return r.x,np.mean(np.abs(e)),1-np.sum(e**2)/np.sum((y-y.mean())**2)
R={}
for lab,use in [('temel',(0,0,0)),('+hacim',(1,0,0)),('+saglik',(0,1,0)),('+rol',(0,0,1)),('hepsi',(1,1,1))]:
  th,mae,r2=fit(use);R[lab]=th;print(lab,'MAE %.1f R2 %.2f'%(mae,r2),'a=%.2f yedek=%.2f k=%.2f p=%.2f mac=%.2f hacim=%.2f saglikx=%.2f rolx=%.2f'%tuple(th))
th=R['hepsi'];yh=pred(th);yb=pred(R['temel'],(0,0,0))
json.dump(dict(th=list(th),rows=[(n,T[n],float(a),float(b)) for n,a,b in zip(N,yh,yb)]),open('fitpre2.json','w'))
for n in ['nikola jokic','victor wembanyama','shai gilgeous-alexander','luka doncic','giannis antetokounmpo','cade cunningham','kawhi leonard','anthony davis','kyrie irving','tyrese maxey','cooper flagg','jayson tatum','anthony edwards','nickeil alexander-walker','jaden mcdaniels']:
  i=N.index(n);print(n,'hedef',round(y[i],1),'temel',round(yb[i],1),'yeni',round(yh[i],1),'sag',sag[i],'rol',rol[i])
print('kalan sapmalar:',[(n,round(a),round(b)) for n,a,b in sorted(zip(N,y,yh),key=lambda x:-abs(x[2]-x[1]))[:12]])
