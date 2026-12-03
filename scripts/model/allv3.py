import numpy as np,json,pickle,datetime,unicodedata,re
exec(open('fixI_r.py').read().replace("out=[(r[0],(r[1] if r[1]>=1.5 else 0.0))+tuple(r[2:]) for r in out]","out=[(r[0],max(0.0,r[1]-1.0))+tuple(r[2:]) for r in out]").replace("pickle.dump(out,open('fixI.pkl','wb'));pickle.dump((ADJ,HLI,AVI),open('fixI_info.pkl','wb'))",""))
NS=set(N)
cand=sorted([(zsum(zvec(v11(BU[k]))[None],THZ[5])[0],k) for k in BU if BU[k]['g']>=8],reverse=True)
repl=np.mean([v11(BU[k]) for _,k in cand[180:240]],0)
def avail(n,team):
  av=1.0;ij=INJ.get(n)
  if n in RETIRED:return 0.0
  if ij and str(ij.get('status','')).lower().startswith('out'):
    Rr=REM.get(team,[]);ret=ij.get('return');stt=(str(ij.get('status',''))+' '+str(ij.get('note',''))).lower()
    if 'out for' in stt and 'season' in stt:return 0.0
    unc=False
    if ret:
      rd=datetime.date.fromisoformat(ret[:10])
      if (rd-datetime.date.fromisoformat(today)).days>=80:unc=True;ret=(rd+datetime.timedelta(days=14)).isoformat()
    miss=sum(1 for dd in Rr if ret and dd<ret) if ret else len(Rr)//4
    av=max(0,1-miss/max(1,len(Rr)))*(0.5 if unc else 1.0)
  return av
EX={};RAWX={}
for n in BU:
  if n in NS:continue
  b=v11(BU[n]);g=BU[n]['g'];ws=1-np.exp(-np.log(2)/15*g)
  x=ws*b+(1-ws)*repl
  team=BU[n].get('nba');tg=TG.get(team,18);wE=tg/(tg+20);shr=min(1,g/max(1,tg))
  gpE=82*(wE*shr+(1-wE)*0.8)
  Zz=zsum(zvec(x)[None],THZ[5])[0];Zh=h2h_punt_vec(x)
  vz=1+THZ[1]*(1-np.exp(-max(0,Zz-THZ[0])*(gpE/70)**THZ[3]/THZ[2]))
  vh=1+THH[1]*(1-np.exp(-max(0,Zh-THH[0])*(gpE/70)**THH[3]/THH[2]))
  v=avail(n,team)*(0.5*vz+0.5*vh)
  RAWX[n]=(v,Zz,Zh,g);EX[n]=max(0.0,v-1.0)
V={}
for r in out:
  if r[0] in('alexandre sarr','nicolas claxton'):continue
  V.setdefault(r[0],r[1])
for n,v in EX.items():V.setdefault(n,v)
pickle.dump(V,open('allv.pkl','wb'))
print(len(out),len(EX),sum(1 for v in EX.values() if v>0),sorted([(round(v),k) for k,v in EX.items() if v>0],reverse=True)[:15])
print('thr',THZ[0],THH[0])
for k,(v,zz,zh,g) in sorted(RAWX.items(),key=lambda t:-t[1][1])[:12]:print(k,round(v,2),round(zz,2),round(zh,3),g,BU[k].get('pts'))
