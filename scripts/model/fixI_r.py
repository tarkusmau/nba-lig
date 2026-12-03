import numpy as np,json,pickle,datetime
part=open('fixH.py').read().split("HL_PROVEN=25")[0]
exec(part);exec(code)
def R(old,new,cnt=1):
  global src
  assert src.count(old)==cnt,(old[:60],src.count(old));src=src.replace(old,new)
R("""def pre_raw(j,n):
  l=v11(vec_last(L[n])) if n in L else None;p=v11(vec_proj(n)) if n in PR else None
  if l is None:return p
  if p is None:return l
  return aL[j]*l+(1-aL[j])*p""","""def _loadL(fn):
  D={}
  for p in json.load(open(RP+'players/'+fn+'.json'))['players']:
    g=f(p['GP*'])
    if g<5:continue
    fm,fa=[f(x) for x in str(p['FGM / A*']).split('/')];tm,ta=[f(x) for x in str(p['FTM / A*']).split('/')]
    D[nm(p['name'])]=dict(g=g,fm=fm,fa=fa,tm=tm,ta=ta,t3=f(p['3PTM']),pts=f(p['PTS']),reb=f(p['REB']),ast=f(p['AST']),st=f(p['ST']),blk=f(p['BLK']),to=f(p['TO']))
  return D
L2=_loadL('iki_sezon_once_ort');L3=_loadL('uc_sezon_once_ort')
def pre_raw(j,n):
  p=v11(vec_proj(n)) if n in PR else None
  parts=[];rem=0.4
  for LL in ((L,L2,L3) if CAREER else (L,)):
    if rem<=1e-9:break
    if n in LL:
      w=rem*min(1,LL[n]['g']/50);parts.append((w,v11(vec_last(LL[n]))));rem-=w
  if not parts:return p
  if p is None:
    s=sum(w for w,_ in parts);return sum(w*v for w,v in parts)/s
  return sum(w*v for w,v in parts)+(1-sum(w for w,_ in parts))*p""")
R("today='2026-11-27'","today='2026-11-28';END='2027-04-04'")
R("      else:REM.setdefault(t,[]).append(dd)","      elif dd<=END:REM.setdefault(t,[]).append(dd)")
R("""  av=1.0;ij=INJ.get(n)
  if ij and str(ij.get('status','')).lower().startswith('out'):
    R=REM.get(team,[]);ret=ij.get('return')
    miss=sum(1 for dd in R if ret and dd<ret) if ret else len(R)//4
    av=max(0,1-miss/max(1,len(R)))""","""  av=1.0;ij=INJ.get(n);UNC=False
  if n in RETIRED:av=0.0
  elif ij and str(ij.get('status','')).lower().startswith('out'):
    R=REM.get(team,[]);ret=ij.get('return');stt=(str(ij.get('status',''))+' '+str(ij.get('note',''))).lower()
    if 'out for' in stt and 'season' in stt:av=0.0
    else:
      if ret:
        rd=datetime.date.fromisoformat(ret[:10])
        if (rd-datetime.date.fromisoformat(today)).days>=80:UNC=True;ret=(rd+datetime.timedelta(days=14)).isoformat()
      miss=sum(1 for dd in R if ret and dd<ret) if ret else len(R)//4
      av=max(0,1-miss/max(1,len(R)))*(0.5 if UNC else 1.0)
  AVI[n]=(round(av,2),UNC)""")
R("  sdecay=max(0,1-f/0.44) # ikinci sezon primi: bu asamada yarisi gider","""  sdecay=max(0,1-f/0.44) # ikinci sezon primi: bu asamada yarisi gider
  gB=BU.get(n,{}).get('g',0);wE=tg/(tg+20);shr=min(1,gB/max(1,tg))
  HE=(1-wE*shr) if HEFIX else 1.0
  GPE=max(gp[j],82*(wE*shr+(1-wE)*gp[j]/82)) if HEFIX else gp[j]""")
R("(gp[j]/70)","(GPE/70)",2)
R("(1+thz[4]*sag[j]*decay)","(1+thz[4]*sag[j]*decay*HE)");R("(1+th[4]*sag[j]*decay)","(1+th[4]*sag[j]*decay*HE)")
R("v=wh*T[n]+wo*(vz*av)+wo*(vh*av)","v=av*(wh*T[n]+wo*vz+wo*vh)")
R("  if x is None:continue\n  team=BU.get(n,{}).get('nba')","""  if x is not None and GROW:
    s_=AG.get(n,[28,8])[1]
    if s_==1:x=x*(1+GR1)
    elif s_==2:x=x*(1+GR2)
  if x is None:continue
  team=BU.get(n,{}).get('nba')""")
a=src.index("def hl_of(n,b,pr_,g):");b_=src.index("  return 15+10*q\n",a)+len("  return 15+10*q\n")
src=src[:a]+"""def hl_of(n,b,pr_,g):
  a_,s_=AG.get(n,[28,8]);a_=AGE33.get(n,a_)
  if pr_ is None or g<=0 or s_<4 or a_<24:return 15
  if zsum(zvec(b)[None],THZ[5])[0]>=zsum(zvec(pr_)[None],THZ[5])[0]:HLI[n]=('iyi',25);return 25
  mb,ml=MPB.get(n),MPL.get(n)
  if not mb or not ml:return 15
  mr=mb/ml
  if a_>=33:
    fb=b[7]/max(b[8],1e-9);fp=pr_[7]/max(pr_[8],1e-9)
    if not(mr>=0.9 and fb>=fp-0.02):HLI[n]=('yas',15);return 15
  q=min(1.0,max(0.0,(mr-0.8)/0.15));HLI[n]=(round(mr,2),round(15+10*q,1))
  return 15+10*q
"""+src[b_:]
src=src.replace("pickle.dump(out,open('fixH.pkl','wb'));pickle.dump((ADJ,HLI),open('fixH_info.pkl','wb'))","")
RETIRED={'kristaps porzingis'};AVI={}
HL_PROVEN=25;PROVEN=True;YFIX=1;STARFIX=1;WSE={};CAREER=True;HEFIX=True;GROW=True;GR1=0.05;GR2=0.025
RK=165

zold="r=least_squares(lambda th:pr(th)-y,[-0.05,117,10,1.0,1.9,0.6,0.06,5],bounds=([-10,10,0.5,0.999,0,0.2,0,0],[5,400,80,1.001,6,1.5,2,5]))"
assert zold in src
src=src.replace(zold,"_zs=np.sort(zsum(PREZ,0.58)[~np.isnan(zsum(PREZ,0.58))])[::-1];R0=_zs[min(RK,len(_zs)-1)];print('R0',R0,len(_zs))\n  r=least_squares(lambda th:pr(th)-y,[R0,117,10,1.0,1.9,0.6,0.06,5],bounds=([R0-1e-3,10,0.5,0.999,0,0.2,0,0],[R0+1e-3,800,200,1.001,6,1.5,2,5]))")
hold="rh=least_squares(resh,x0,bounds=([-1,10,0.01,0.999,0,0,0],[1,500,5,1.001,6,2,8]))"
assert hold in src
src=src.replace(hold,"_hs=np.sort(ZHP[ok])[::-1];H0=_hs[min(RK,len(_hs)-1)];print('H0',H0,len(_hs));x0[0]=H0\nrh=least_squares(resh,x0,bounds=([H0-1e-4,10,0.01,0.999,0,0,0],[H0+1e-4,1000,20,1.001,6,2,8]))")
exec(src)
out=[(r[0],(r[1] if r[1]>=1.5 else 0.0))+tuple(r[2:]) for r in out]
pickle.dump(out,open('fixI.pkl','wb'));pickle.dump((ADJ,HLI,AVI),open('fixI_info.pkl','wb'))
print('done',len(out))
