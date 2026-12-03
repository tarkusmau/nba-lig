exec(open('h2h2.py').read())
import pickle
RPX='/tmp/claude-0/repo/'
def load(f):
  out={}
  for p in json.load(open(RPX+f'players/{f}.json'))['players']:
    g=f_(p.get('GP*'))
    if g<=0:continue
    fm,fa=[f_(x) for x in str(p.get('FGM / A*','0/0')).split('/')];tm,ta=[f_(x) for x in str(p.get('FTM / A*','0/0')).split('/')]
    out[nm(p['name'])]=dict(g=g,pts=f_(p['PTS']),reb=f_(p['REB']),ast=f_(p['AST']),st=f_(p['ST']),blk=f_(p['BLK']),tpm=f_(p['3PTM']),to=f_(p['TO']),fgm=fm,fga=fa,ftm=tm,fta=ta,nba=p.get('nba'))
  return out
def f_(x):
  try:return float(str(x).replace(',',''))
  except:return 0.0
BU=load('bu_sezon_ort');S14=load('son14_ort')
K11=['pts','reb','ast','st','blk','tpm','to','fgm','fga','ftm','fta']
def v11(d):return np.array([d[k] for k in K11],float)
def pre_raw(j,n):
  l=v11(vec_last(L[n])) if n in L else None;p=v11(vec_proj(n)) if n in PR else None
  if l is None:return p
  if p is None:return l
  return aL[j]*l+(1-aL[j])*p
# sezon ici harman: senin formulun (bu sezon agirligi 15 macta %50) + %10 form
def blend(j,n):
  pr_=pre_raw(j,n)
  if pr_ is None and n not in BU:return None
  if n not in BU:return pr_
  b=v11(BU[n]);g=BU[n]['g'];ws=1-np.exp(-np.log(2)/15*g)
  base=b if pr_ is None else ws*b+(1-ws)*pr_
  if n in S14 and S14[n]['g']>=3:base=0.9*base+0.1*v11(S14[n])
  return base
# --- z modeli: esit carpan, oynaklik, -2 negatif sinir, en kotu %100 sayilir (senin secimin), pay etkisi yok
def zvec(x):
  d=dict(zip(K11,x));z=[]
  vals=[d['pts'],d['reb'],d['ast'],d['st'],d['blk'],d['tpm'],-d['to'],d['fgm']-mfg*d['fga'],d['ftm']-mft*d['fta']]
  for v,(m,s) in zip(vals,M):z.append((v-m)/s)
  return np.clip(z,-2,None)
PREZ=[];PREW=[]
for j,n in enumerate(N):
  x=pre_raw(j,n);PREZ.append(zvec(x) if x is not None else np.full(9,np.nan))
PREZ=np.array(PREZ)
def zsum(Zm,v):W=np.ones(9);W[[3,7,8]]*=v;return np.nansum(Zm*W,-1)
def zdollar(Z,th,j):return (1+th[1]*(1-np.exp(-np.maximum(0,Z-th[0])/th[2])))
def fitz():
  def pr(th):
    Z=zsum(PREZ,th[5]);base=(1+th[1]*(1-np.exp(-np.maximum(0,Z-th[0])*(gp/70)**th[3]/th[2])))*(1+th[4]*sag)
    return base*(1+th[6]*young*(1+th[7]*soph))*(1-0.03*old)
  r=least_squares(lambda th:pr(th)-y,[-0.05,117,10,0.5,1.9,0.6,0.06,5],bounds=([-10,10,0.5,0,0,0.2,0,0],[5,400,80,3,6,1.5,2,5]))
  e=pr(r.x)-y;return r.x,np.mean(np.abs(e))
THZ,maez=fitz()
THH=json.load(open('fit_wp_punt.json'))['th']
def h2h_punt_vec(x):
  d=GPW*(x-AVG);own=cats_of(TT+d)
  P=norm.cdf((own[:,None,:]-OPP[None,:,:])/(np.sqrt(2)*H));m=~np.eye(nS,dtype=bool)
  pc=P[m].mean(0)-PC0;w=int(np.argmin(pc))
  if pc[w]<0:P[...,w]=P0[...,w]
  return pbin_ge5(P[m]).mean()-WP0
# zaman/sezon
sch=json.load(open(RPX+'nba_schedule.json'))['days'];today='2026-11-27';TG={};REM={}
for dd,gs in sch.items():
  for x in gs:
    for t in (x['away'],x['home']):
      if dd<today:TG[t]=TG.get(t,0)+1
      else:REM.setdefault(t,[]).append(dd)
INJ={nm(x['name']):x for x in json.load(open(RPX+'injuries.json'))['injuries']}
out=[]
for j,n in enumerate(N):
  x=blend(j,n)
  if x is None:continue
  team=BU.get(n,{}).get('nba');tg=TG.get(team,18);f=tg/82
  wh=0.5*max(0,1-f/0.6);wo=(1-wh)/2
  decay=max(0,1-f/0.6)   # sezon oncesi bilgilerin (saglik notu) erimesi = hedefle ayni
  sdecay=max(0,1-f/0.44) # ikinci sezon primi: bu asamada yarisi gider
  # mevcut sakatlik: donus tarihine kadar kalan maclar
  av=1.0;ij=INJ.get(n)
  if ij and str(ij.get('status','')).lower().startswith('out'):
    R=REM.get(team,[]);ret=ij.get('return')
    miss=sum(1 for dd in R if ret and dd<ret) if ret else len(R)//4
    av=max(0,1-miss/max(1,len(R)))
  mult_common=(1+0.0)*(1-0.03*old[j])
  # z
  thz=THZ;Zz=zsum(zvec(x)[None],thz[5])[0]
  vz=(1+thz[1]*(1-np.exp(-np.maximum(0,Zz-thz[0])*(gp[j]/70)**thz[3]/thz[2])))*(1+thz[4]*sag[j]*decay)*(1+thz[6]*young[j]*(1+thz[7]*soph[j]*sdecay))*mult_common
  # h2h
  th=THH;Zh=h2h_punt_vec(x)
  vh=(1+th[1]*(1-np.exp(-np.maximum(0,Zh-th[0])*(gp[j]/70)**th[3]/th[2])))*(1+th[4]*sag[j]*decay)*(1+th[5]*young[j]*(1+th[6]*soph[j]*sdecay))*mult_common
  v=wh*T[n]+wo*(vz*av)+wo*(vh*av)
  out.append((n,float(v),T[n],float(vz*av),float(vh*av),wh,av,BU.get(n,{}).get('g',0)))
out.sort(key=lambda r:-r[1])
pickle.dump(out,open('inseason.pkl','wb'))
print('z modeli yeniden (en kotu %100): MAE',round(maez,1))
for r in out[:12]:print(r[0],round(r[1]),round(r[2]),round(r[3]),round(r[4]),round(r[5],2),round(r[6],2),r[7])
