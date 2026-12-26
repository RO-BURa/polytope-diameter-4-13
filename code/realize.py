#!/usr/bin/env python3
"""Try to realize a simplicial 3-sphere (facet list from a SAT model) as the boundary of a
convex 4-polytope with vertices in R^4: find points p_0..p_{n-1} with
sigma_T * det[1 p_T ; 1 p_x] > 0 for every facet T and every x not in T.
Usage: realize.py n model.txt [tries]   (model = kissat output with v-lines)"""
import sys, numpy as np
from itertools import combinations
n=int(sys.argv[1]); out=sys.argv[2]; tries=int(sys.argv[3]) if len(sys.argv)>3 else 50
val={}
for line in open(out):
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
facets=[]
for T in combinations(range(n),4):
    ss={sg(T+(x,)) for x in range(n) if x not in T}
    if len(ss)==1: facets.append((T,ss.pop()))
cons=[(list(T)+[x],s) for T,s in facets for x in range(n) if x not in T]
idx=np.array([c for c,_ in cons]); sig=np.array([s for _,s in cons],float)
def dets(P):
    H=np.concatenate([np.ones((n,1)),P],axis=1)
    M=H[idx]  # (m,5,5)
    return np.linalg.det(M)
rng=np.random.default_rng(0)
best=-1e9
for t in range(tries):
    P=rng.normal(size=(n,4))
    lr=0.05
    for it in range(4000):
        H=np.concatenate([np.ones((n,1)),P],axis=1)
        M=H[idx]; d=np.linalg.det(M)*sig
        sc=np.abs(d).mean()+1e-12
        z=d/sc
        m=z.min()
        if m>0.0 and it>50: break
        # loss = sum softplus(-k z)
        k=10.0
        w=-k/(1+np.exp(k*z))  # d loss/d z
        # gradient of det wrt matrix = det * inv^T
        inv=np.linalg.inv(M)
        g=(d/sc*sig)[:,None,None]*0+ (np.linalg.det(M))[:,None,None]*np.transpose(inv,(0,2,1))
        g=g*(w*sig/sc)[:,None,None]
        G=np.zeros_like(H)
        for j in range(5):
            np.add.at(G,idx[:,j],g[:,j,:])
        P-=lr*G[:,1:]/ (np.abs(G[:,1:]).max()+1e-12)
        P=(P-P.mean(0)); P/=np.abs(P).max()
    H=np.concatenate([np.ones((n,1)),P],axis=1)
    m=(np.linalg.det(H[idx])*sig).min()
    best=max(best,m)
    if m>0:
        print("REALIZED try",t,"min margin",m); np.save(out+'.points.npy',P); break
print("facets",len(facets),"best min margin",best)
