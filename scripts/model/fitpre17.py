exec(open('fitpre16.py').read().split("r=least_squares")[0])
AG=json.load(open('ages.json'))
age=np.array([AG.get(n,[28,8])[0] for n in N],float);sea=np.array([AG.get(n,[28,8])[1] for n in N])
young=np.maximum(0,25-age)/5;soph=(sea==2).astype(float);old=np.maximum(0,age-37)
def pred(th):
  Z=Zof(th[5]);g,s2,d=th[6:9]
  base=(1+th[1]*(1-np.exp(-np.maximum(0,Z-th[0])*(gp/70)**th[3]/th[2])))*(1+th[4]*sag)
  return base*(1+g*young*(1+s2*soph))*(1-d*old)
r=least_squares(lambda th:pred(th)-y,[-0.05,117,10,0.5,1.9,0.61,0.2,0.5,0.02],bounds=([-10,10,0.5,0,0,0.2,0,0,0],[5,400,80,3,6,1.5,2,5,0.1]));e=pred(r.x)-y;R=dict(zip(N,pred(r.x)))
print('oynaklik=%.2f gelisim=%.2f ikinci_sezon_ek=%.2f yas_dususu=%.3f'%tuple(r.x[5:9]),'MAE %.1f R2 %.2f'%(np.mean(np.abs(e)),1-np.sum(e**2)/np.sum((y-y.mean())**2)))
old16={n:b for n,a,b in json.load(open('fitpre16.json'))['rows']}
for n in ['nikola jokic','victor wembanyama','shai gilgeous-alexander','luka doncic','giannis antetokounmpo','cade cunningham','anthony edwards','jayson tatum','cooper flagg','tyrese maxey','paolo banchero','kon knueppel','vj edgecombe','dylan harper','cameron boozer','lebron james','kevin durant','stephen curry','al horford','kawhi leonard','anthony davis']:
  if n in R:print(n,int(AG.get(n,[0,0])[0]) or '-',round(T[n]),round(old16[n]),round(R[n]))
json.dump(dict(th=list(r.x),rows=[(n,T[n],float(R[n])) for n in N]),open('fitpre17.json','w'))
