exec(open('h2h.py').read().split("if __name__")[0])
# Lig takim-haftalari (2-5. hafta), gercek dagilim
TT=np.array([[t['pts'],t['reb'],t['ast'],t['st'],t['blk'],t['tpm'],t['to'],t['fgm'],t['fga'],t['ftm'],t['fta']] for t in rows],float)
nS=len(TT);H=np.array([sd[c] for c in cat]+[sd['fg'],sd['ft']])*0.5
def cats_of(X):  # X: (...,11) -> 9 kategori (TO ters)
  return np.stack([X[...,0],X[...,1],X[...,2],X[...,3],X[...,4],X[...,5],-X[...,6],X[...,7]/X[...,8],X[...,9]/X[...,10]],-1)
OPP=cats_of(TT)  # (nS,9)
def vec11(v):return np.array([v['pts'],v['reb'],v['ast'],v['st'],v['blk'],v['tpm'],v['to'],v['fgm'],v['fga'],v['ftm'],v['fta']])
AVG=np.array([avg[c] for c in ['pts','reb','ast','st','blk','tpm','to','fgm','fga','ftm','fta']])
def pbin_ge5(P):  # P (...,9) -> P(>=5)
  dp=np.zeros(P.shape[:-1]+(10,));dp[...,0]=1
  for k in range(9):
    q=P[...,k][...,None];dp[...,1:]=dp[...,1:]*(1-q)+dp[...,:-1]*q;dp[...,0]*=(1-q[...,0])
  return dp[...,5:].sum(-1)+0.0
BASE=None
def h2h_val(v,base_vec=AVG):
  d=GPW*(vec11(v)-base_vec)
  own=cats_of(TT+d)  # (nS,9)
  P=norm.cdf((own[:,None,:]-OPP[None,:,:])/(np.sqrt(2)*H))  # (nS,nS,9)
  m=~np.eye(nS,dtype=bool)
  ec=P[m].sum(-1).mean();wp=pbin_ge5(P[m]).mean()
  pc=P[m].mean(0)
  return ec,wp,pc
own0=cats_of(TT);P0=norm.cdf((own0[:,None,:]-OPP[None,:,:])/(np.sqrt(2)*H));m0=~np.eye(nS,dtype=bool)
EC0=P0[m0].sum(-1).mean();WP0=pbin_ge5(P0[m0]).mean();PC0=P0[m0].mean(0)
