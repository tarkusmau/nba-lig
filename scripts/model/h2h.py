exec(open('fitpre22.py').read().split("\nrr=least_squares")[0])
from scipy.stats import norm
import openpyxl
W_=json.load(open(RP+'data.json'))['weeks']
rows=[t for k in ('2','3','4','5') for t in W_[k]['teams']]
cat=['pts','reb','ast','st','blk','tpm','to']
GPW=np.mean([t['gp'] for t in rows])/10   # aktif oyuncu basina haftalik mac
tot={c:np.array([t[c] for t in rows],float) for c in cat+['fgm','fga','ftm','fta']}
mu={c:tot[c].mean() for c in tot};sd={c:tot[c].std() for c in cat}
fgp=tot['fgm']/tot['fga'];ftp=tot['ftm']/tot['fta'];sd['fg']=fgp.std();sd['ft']=ftp.std()
gpw=np.mean([t['gp'] for t in rows])
avg={c:mu[c]/gpw for c in tot}   # ortalama oyuncu mac basi
sh=openpyxl.load_workbook(A+'220fa832-fantasy_100_kadro_simulasyon_2.xlsx',data_only=True)['9-Cat Sıralaması']
PR={nm(r[2]):dict(pts=r[6],reb=r[7],ast=r[8],st=r[9],blk=r[10],tpm=r[11],to=r[12],fgp=r[13],ftp=r[14]) for r in sh.iter_rows(min_row=5,values_only=True) if r[2] and isinstance(r[24],(int,float))}
def vec_last(x):return dict(pts=x['pts'],reb=x['reb'],ast=x['ast'],st=x['st'],blk=x['blk'],tpm=x['t3'],to=x['to'],fgm=x['fm'],fga=x['fa'],ftm=x['tm'],fta=x['ta'])
def vec_proj(n):
  p=PR[n];l=L.get(n)
  if l and l['pts']>0:fga=l['fa']*p['pts']/l['pts'];fta=l['ta']*p['pts']/l['pts']
  else:fga=p['pts']*0.80;fta=p['pts']*0.25
  return dict(pts=p['pts'],reb=p['reb'],ast=p['ast'],st=p['st'],blk=p['blk'],tpm=p['tpm'],to=p['to'],fgm=p['fgp']*fga,fga=fga,ftm=p['ftp']*fta,fta=fta)
def winp(v,vol=1.0,ex_ast=False):
  g=GPW;out=[]
  for c in cat:
    d=g*(v[c]-avg[c])*(-1 if c=='to' else 1);out.append(norm.cdf(d/(sd[c]*np.sqrt(2)))-0.5)
  for m,a,s in (('fgm','fga','fg'),('ftm','fta','ft')):
    base=mu[m]/mu[a];new=(mu[m]+g*(v[m]-avg[m]))/(mu[a]+g*(v[a]-avg[a]));out.append(norm.cdf((new-base)/(sd[s]*np.sqrt(2)))-0.5)
  out=np.array(out)
  if ex_ast:out[2]=0
  return out  # pts reb ast st blk 3pm to fg ft
VL={n:winp(vec_last(L[n])) for n in L};VP={n:winp(vec_proj(n)) for n in PR}
if __name__=='__main__':
  print('haftalik takim ort',{c:round(mu[c]) for c in cat},'sd',{c:round(sd[c],1) for c in cat},'FG sd %.3f FT sd %.3f'%(sd['fg'],sd['ft']),'oyuncu/hafta mac %.2f'%GPW)
  for n in ['giannis antetokounmpo','walker kessler','nikola jokic','victor wembanyama','shai gilgeous-alexander','luka doncic','dyson daniels']:
    print(n,'P',np.round(VP[n],3),'toplam %.2f'%VP[n].sum())
