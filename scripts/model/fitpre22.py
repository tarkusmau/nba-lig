exec(open('fitpre17.py').read().replace("young=np.maximum(0,25-age)/5","young=np.maximum(0,26-age)/6").split("\nr=least_squares")[0])
import openpyxl
glast=np.array([L[n]['g'] if n in L else 0 for n in N],float);aL=0.4*np.minimum(1,glast/50)
# esit carpan, baskinlik primi yok (pozitif sinirsiz, negatif -2)
RL0=np.array([np.clip(RZL[n],-2,None) if n in RZL else [np.nan]*9 for n in N]);RP0=np.array([np.clip(RPJ[n],-2,None) if n in RPJ else [np.nan]*9 for n in N])
TS=json.load(open(RP+'teamstats_totals.json'))['tables'][0]['rows']
ck=[('pts','PTS'),('reb','REB'),('ast','AST'),('st','ST'),('blk','BLK'),('t3','3PTM')]
TA={b:np.mean([float(r[b]) for r in TS]) for a,b in ck}
sh=openpyxl.load_workbook(A+'220fa832-fantasy_100_kadro_simulasyon_2.xlsx',data_only=True)['9-Cat Sıralaması']
PR={nm(r[2]):dict(pts=r[6],reb=r[7],ast=r[8],st=r[9],blk=r[10],t3=r[11]) for r in sh.iter_rows(min_row=5,values_only=True) if r[2] and isinstance(r[24],(int,float))}
def shr(d):return np.array([d[a]/TA[b]*100 for a,b in ck])
SH=[]
for j,n in enumerate(N):
  l=shr(L[n]) if n in L else None;p=shr(PR[n]) if n in PR else None
  SH.append(p if l is None else (l if p is None else aL[j]*l+(1-aL)[j]*p) if p is not None else l)
SH=np.array([s if s is not None else np.zeros(6) for s in SH])
THR=np.percentile(SH[y>=10],95,axis=0)   # her kategoride ilk %5'in esigi
EXC=np.maximum(0,SH/THR-1)              # esigi asan oran
def pr(th):
  W=np.ones(9);W[[3,7,8]]*=th[5]
  cl=np.nansum(RL0*W,1);cp=np.nansum(RP0*W,1);cl[np.all(np.isnan(RL0),1)]=np.nan;cp[np.all(np.isnan(RP0),1)]=np.nan
  Z=np.nan_to_num(np.where(np.isnan(cl),cp,np.where(np.isnan(cp),cl,aL*cl+(1-aL)*cp)),nan=-5)+th[8]*EXC.sum(1)
  base=(1+th[1]*(1-np.exp(-np.maximum(0,Z-th[0])*(gp/70)**th[3]/th[2])))*(1+th[4]*sag)
  return base*(1+th[6]*young*(1+th[7]*soph))*(1-0.03*old)
rr=least_squares(lambda th:pr(th)-y,[-0.05,117,10,0.5,1.9,0.6,0.06,5,2],bounds=([-10,10,0.5,0,0,0.2,0,0,0],[5,400,80,3,6,1.5,2,5,30]));e=pr(rr.x)-y;R=dict(zip(N,pr(rr.x)))
lab=['PTS','REB','AST','ST','BLK','3PM']
print('esikler (takim toplaminin %%):',dict(zip(lab,np.round(THR,2))))
print('oynaklik %.2f etki_payi %.2f'%(rr.x[5],rr.x[8]),'MAE %.1f R2 %.2f'%(np.mean(np.abs(e)),1-np.sum(e**2)/np.sum((y-y.mean())**2)))
ex=[(N[j],{lab[c]:round(SH[j][c],2) for c in range(6) if EXC[j][c]>0}) for j in range(len(N)) if EXC[j].sum()>0]
print('etkilenen oyuncular:',len(ex));[print('  ',n,d,'bonus z +%.1f'%(rr.x[8]*EXC[N.index(n)].sum())) for n,d in sorted(ex,key=lambda x:-EXC[N.index(x[0])].sum())[:20]]
for n in ['nikola jokic','victor wembanyama','shai gilgeous-alexander','luka doncic','giannis antetokounmpo','jayson tatum','cade cunningham','anthony davis','walker kessler','tyrese maxey']:print(n,round(T[n]),round(R[n]))
json.dump(dict(th=list(rr.x),thr=list(THR),rows=[(n,T[n],float(R[n])) for n in N]),open('fitpre22.json','w'))
