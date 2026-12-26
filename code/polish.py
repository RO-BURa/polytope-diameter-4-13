#!/usr/bin/env python3
"""Increase the minimum normalized margin of a numeric realization, then round to integers
and verify exactly. Usage: polish.py n model.txt points.npy out_prefix"""
import sys, numpy as np
from itertools import combinations
n=int(sys.argv[1]); model=sys.argv[2]; P=np.load(sys.argv[3]); pre=sys.argv[4]
val={}
for line in open(model):
    if line.startswith('v'):
        for x in map(int,line.split()[1:]):
            if x: val[abs(x)]=x>0
chi={}; v=0
for B in combinations(range(n),5):
    v+=1; chi[B]=1 if val[v] else -1
def sg(t):
    s=1
    for i in range(len(t)):
        for j in range(i+1,len(t)):
            if t[i]>t[j]: s=-s
    return chi[tuple(sorted(t))]*s
cons=[]
for T in combinations(range(n),4):
    ss={sg(T+(x,)) for x in range(n) if x not in T}
    if len(ss)==1:
        s=ss.pop(); cons+= [(list(T)+[x],s) for x in range(n) if x not in T]
idx=np.array([c for c,_ in cons]); sig=np.array([s for _,s in cons],float)
def margins(P):
    H=np.concatenate([np.ones((n,1)),P],axis=1); M=H[idx]
    d=np.linalg.det(M)*sig
    # normalize by product of row norms of edge vectors (scale-free)
    E=M[:,1:,1:]-M[:,:1,1:]
    nrm=np.prod(np.linalg.norm(E,axis=2),axis=1)
    return d/nrm, M, d, nrm
rng=np.random.default_rng(1)
cur=margins(P)[0].min(); print("start",cur)
step=0.02
for it in range(20000):
    Q=P+rng.normal(size=P.shape)*step
    m=margins(Q)[0].min()
    if m>cur: P,cur=Q,m
    if it%2000==1999: step*=0.7; print(it,cur,flush=True)
np.save(pre+'_polished.npy',P)
# integer rounding: scale and round, check exactly
from fractions import Fraction
def exact_det(rows):
    A=[[Fraction(x) for x in r] for r in rows]; m=len(A); det=Fraction(1)
    for c in range(m):
        p=next((r for r in range(c,m) if A[r][c]!=0),None)
        if p is None: return Fraction(0)
        if p!=c: A[c],A[p]=A[p],A[c]; det=-det
        det*=A[c][c]
        for r in range(c+1,m):
            fct=A[r][c]/A[c][c]
            for k in range(c,m): A[r][k]-=fct*A[c][k]
    return det
for S in (10,30,100,300,1000,3000,10000,100000):
    Z=np.rint(P/np.abs(P).max()*S).astype(int)
    ok=True
    for (c,s) in cons:
        d=exact_det([[1]+list(Z[i]) for i in c])
        if d==0 or (d>0)!=(s>0): ok=False; break
    print("scale",S,"ok",ok)
    if ok:
        np.savetxt(pre+'_int.txt',Z,fmt='%d'); break
