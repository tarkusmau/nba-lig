import numpy as np,json,pickle
code=open('fixC3.py').read().split("res={}")[0]
code=code.replace("""      rows=[r for r in GLP[n] if played(r) and r[0] in sd]
      xw=blend(j,n,agg(rows))
      if xw is None:continue
      x=(1-pa)*x+pa*xw;ADJ[n]=(s,len(rows),round(pa,2))""","""      tg_=TG.get(tm,18);miss_=tg_-len(sd)
      if miss_<5 or miss_/max(1,tg_)<0.4 or pa<=0:continue
      W_=[r for r in GLP[n] if played(r) and r[0] in sd];WO=[r for r in GLP[n] if played(r) and r[0] not in sd]
      if len(WO)<3:continue
      aw=v11(agg(W_));ao=v11(agg(WO));gw=len(W_);K_=8.0
      if gw>=4:
        raw=np.where(ao>0.2,aw/np.maximum(ao,1e-9),1.0);r=np.clip(1+(raw-1)*gw/(gw+K_),0.85,1.15)
      else:
        r=np.ones(11);r[[0,2,5,6,7,8,9,10]]=0.95
      u=r
      x=x*((1-pa)+pa*r);ADJ[n]=(s,gw,len(WO),round(pa,2),np.round(r[[0,1,3,5,7,8]],2).tolist())""")
HL_PROVEN=25;PROVEN=True;YFIX=1;STARFIX=1;WSE={}
exec(code);exec(src)
print('ADJ');[print(' ',k,v) for k,v in ADJ.items()]
print('STARS',[(s,t,r,TG.get(t,18)-len(sd)) for s,t,r,sd in STARS])
pickle.dump(out,open('fixH.pkl','wb'));pickle.dump((ADJ,HLI),open('fixH_info.pkl','wb'))
