import numpy as np,json,pickle
from scipy.optimize import least_squares
src=open('inseason.py').read()
src=src.replace("""  b=v11(BU[n]);g=BU[n]['g'];ws=1-np.exp(-np.log(2)/15*g)
  base=b if pr_ is None else ws*b+(1-ws)*pr_""","""  b=v11(BU[n]);g=BU[n]['g'];ws=1-np.exp(-np.log(2)/15*g)
  if sea[j]==1 and pr_ is not None:ws=ws+(1-ws)*(25/55)/2
  team=BU[n].get('nba');f=TG.get(team,18)/82;wh_=0.5*max(0,1-f/0.6);ws=min(1.0,ws/(1-wh_))
  base=b if pr_ is None else ws*b+(1-ws)*pr_""")
# gamma=1 sabit (z)
src=src.replace("bounds=([-10,10,0.5,0,0,0.2,0,0],[5,400,80,3,6,1.5,2,5])","bounds=([-10,10,0.5,0.999,0,0.2,0,0],[5,400,80,1.001,6,1.5,2,5])").replace("[-0.05,117,10,0.5,1.9,0.6,0.06,5],bounds","[-0.05,117,10,1.0,1.9,0.6,0.06,5],bounds")
# H2H yeniden fit, gamma=1
src=src.replace("THH=json.load(open('fit_wp_punt.json'))['th']","""THH0=json.load(open('fit_wp_punt.json'))['th']
def h2h_punt_vec(x):
  d=GPW*(x-AVG);own=cats_of(TT+d)
  P=norm.cdf((own[:,None,:]-OPP[None,:,:])/(np.sqrt(2)*H));m=~np.eye(nS,dtype=bool)
  pc=P[m].mean(0)-PC0;w=int(np.argmin(pc))
  if pc[w]<0:P[...,w]=P0[...,w]
  return pbin_ge5(P[m]).mean()-WP0
ZHP=np.array([h2h_punt_vec(pre_raw(j,n)) if pre_raw(j,n) is not None else np.nan for j,n in enumerate(N)])
def prh(th):
  return (1+th[1]*(1-np.exp(-np.maximum(0,ZHP-th[0])*(gp/70)**th[3]/th[2])))*(1+th[4]*sag)*(1+th[5]*young*(1+th[6]*soph))*(1-0.03*old)
ok=~np.isnan(ZHP)
def resh(th):e=prh(th)-y;return np.where(ok,e,0)
x0=list(THH0);x0[3]=1.0
rh=least_squares(resh,x0,bounds=([-1,10,0.01,0.999,0,0,0],[1,500,5,1.001,6,2,8]))
THH=list(rh.x)
print('H2H fit MAE eski',round(np.mean(np.abs(np.where(ok,prh(THH0)-y,0))),2),'yeni',round(np.mean(np.abs(resh(THH))),2))""")
src=src.replace("pickle.dump(out,open('inseason.pkl','wb'))","pickle.dump(out,open('fixB.pkl','wb'))").split("print('z modeli")[0]
exec(src)
print('Z fit MAE',round(maez,2),'THZ',np.round(THZ,3));print('THH',np.round(THH,3))
pickle.dump(out,open('fixB.pkl','wb'))
