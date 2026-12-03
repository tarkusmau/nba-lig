import numpy as np,json,pickle
HL_PROVEN=30; STAR_T=25
fb=open('fixB.py').read().split('\nexec(src)')[0]
exec(fb)
src=src.replace("def blend(j,n):\n  pr_=pre_raw(j,n)","""def _mp(s):
  try:a,b=str(s).split(':');return int(a)+int(b)/60
  except:return None
MPB={nm(p['name']):_mp(p.get('MPG')) for p in json.load(open('/tmp/chk/players/bu_sezon_ort.json'))['players']}
MPL={nm(p['name']):_mp(p.get('MPG')) for p in json.load(open('/tmp/chk/players/gecen_sezon_ort.json'))['players']}
HLI={}
AGE33={'lebron james': 41, 'kevin durant': 38, 'stephen curry': 38, 'james harden': 37, 'al horford': 40, 'demar derozan': 37, 'mike conley': 39, 'jrue holiday': 36, 'kawhi leonard': 35, 'jimmy butler': 37, 'paul george': 36, 'russell westbrook': 38, 'klay thompson': 36, 'draymond green': 36, 'brook lopez': 38, 'rudy gobert': 34, 'kyrie irving': 34, 'nikola vucevic': 36, 'damian lillard': 36, 'cj mccollum': 35, 'khris middleton': 35, 'bradley beal': 33, 'andre drummond': 33, 'tobias harris': 34, 'dennis schroder': 33, 'jonas valanciunas': 34, 'anthony davis': 33, 'norman powell': 33, 'steven adams': 33, 'kevin love': 38, 'nicolas batum': 37, 'kyle lowry': 40, 'chris paul': 41, 'bogdan bogdanovic': 34, 'kentavious caldwell-pope': 33, 'gary trent': 32}
def hl_of(n,b,pr_,g):
  a_,s_=AG.get(n,[28,8]);a_=AGE33.get(n,a_)
  if pr_ is None or g<=0 or s_<4 or a_<24 or a_>=33:return 15
  if zsum(zvec(b)[None],THZ[5])[0]>=zsum(zvec(pr_)[None],THZ[5])[0]:return 15
  mb,ml=MPB.get(n),MPL.get(n)
  if not mb or not ml:return 15
  q=min(1.0,max(0.0,(mb/ml-0.8)/0.15));HLI[n]=(round(mb/ml,2),round(15+10*q,1))
  return 15+10*q
def blend(j,n,bu=None):
  pr_=pre_raw(j,n)""")
src=src.replace("""  b=v11(BU[n]);g=BU[n]['g'];ws=1-np.exp(-np.log(2)/15*g)""","""  B_=bu if bu is not None else BU[n];b=v11(B_);g=B_['g']
  hl=hl_of(n,b,pr_,g) if (PROVEN and bu is None) else 15
  ws=1-np.exp(-np.log(2)/hl*g) if g>0 else 0.0""")
src=src.replace("""  base=b if pr_ is None else ws*b+(1-ws)*pr_""","""  if bu is None:WSE[n]=ws if pr_ is not None else 1.0
  base=b if pr_ is None else ws*b+(1-ws)*pr_""")
src=src.replace("  if n in S14 and S14[n]['g']>=3:base","  if bu is None and n in S14 and S14[n]['g']>=3:base")
src=src.replace("*(1+thz[6]*young[j]*(1+thz[7]*soph[j]*sdecay))","*(1+thz[6]*young[j]*(1+thz[7]*soph[j]*sdecay)*((1-WSE.get(n,0)) if YFIX else 1))")
src=src.replace("*(1+th[5]*young[j]*(1+th[6]*soph[j]*sdecay))","*(1+th[5]*young[j]*(1+th[6]*soph[j]*sdecay)*((1-WSE.get(n,0)) if YFIX else 1))")
# yildiz yoklugu: takim arkadasi icin donus sonrasi 'yildizla birlikte' istatistik
src=src.replace("out=[]\nfor j,n in enumerate(N):\n  x=blend(j,n)","""out=[];ADJ={}
GLP={nm(k):v for k,v in json.load(open('/tmp/chk/gamelog.json'))['p'].items()}
def played(r):return len(r)>5 and r[4]>0
STARS=[]
for s,ij in INJ.items():
  if str(ij.get('status','')).lower().startswith('out') and ij.get('return') and T.get(s,0)>=STAR_T and s in GLP:
    STARS.append((s,BU.get(s,{}).get('nba') or ij.get('nba'),ij['return'],{r[0] for r in GLP[s] if played(r)}))
def agg(rows):
  k=len(rows);d={'g':k}
  if k==0:
    for c in K11:d[c]=0.0
    return d
  idx={'pts':5,'reb':6,'ast':7,'st':8,'blk':9,'to':10,'tpm':11,'fgm':12,'fga':13,'ftm':14,'fta':15}
  for c in K11:d[c]=sum(r[idx[c]] for r in rows)/k
  return d
for j,n in enumerate(N):
  x=blend(j,n)
  if STARFIX and x is not None and n in BU and n in GLP:
    tm=BU[n].get('nba')
    for s,stm,ret,sd in STARS:
      if s==n or stm!=tm:continue
      R_=REM.get(tm,[]);pa=sum(1 for dd in R_ if dd>=ret)/max(1,len(R_))
      rows=[r for r in GLP[n] if played(r) and r[0] in sd]
      xw=blend(j,n,agg(rows))
      if xw is None:continue
      x=(1-pa)*x+pa*xw;ADJ[n]=(s,len(rows),round(pa,2))""")
open('fixC_src.py','w').write(src)
res={}
for lab,(PROVEN,YFIX,STARFIX) in {'B':(False,False,False),'C':(True,True,True)}.items():
  WSE={};exec(src);res[lab]={r[0]:r for r in out}
  if lab=='C':print('ADJ',ADJ);print('STARS',[(s,t,r) for s,t,r,_ in STARS])
pickle.dump(res['C'],open('fixC.pkl','wb'))
show=['cooper flagg','vj edgecombe','dylan harper','cameron boozer','kon knueppel','jaden mcdaniels','julius randle','naz reid','kevin durant','josh giddey','lamelo ball','amen thompson','jalen williams','scottie barnes','yaxel lendeborg','darius acuff','victor wembanyama','nikola jokic','shai gilgeous-alexander','giannis antetokounmpo','jayson tatum','anthony davis','kyrie irving','nickeil alexander-walker','og anunoby','jarrett allen','immanuel quickley','jalen smith','ty jerome','trae young','tyrese haliburton']
for n in show:
  if n in res['C']:print(f"{n}|{res['B'][n][1]:.0f}|{res['C'][n][1]:.0f}|{AG.get(n,[28,8])}")
