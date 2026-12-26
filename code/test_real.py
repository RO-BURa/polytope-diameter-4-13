import sys, random, subprocess
from itertools import combinations
from fractions import Fraction
import numpy as np
n=int(sys.argv[1]); cnf=sys.argv[2]; seed=int(sys.argv[3])
rng=np.random.default_rng(seed)
P=rng.normal(size=(n,4))
if seed%2: P=P/np.linalg.norm(P,axis=1)[:,None]  # all on sphere -> all vertices
var=0; chi={}
for B in combinations(range(n),5):
    var+=1; M=np.hstack([np.ones((5,1)),P[list(B)]]); chi[B]=(var, 1 if np.linalg.det(M)>0 else -1)
asg={}
for B,(v,s) in chi.items(): asg[v]=s>0
def sgn(t):
    s=1
    for i in range(len(t)):
        for j in range(i+1,len(t)):
            if t[i]>t[j]: s=-s
    return chi[tuple(sorted(t))][1]*s
nf=0
for T in combinations(range(n),4):
    var+=1
    ss={sgn(T+(x,)) for x in range(n) if x not in T}
    asg[var]=(len(ss)==1); nf+=len(ss)==1
bad=0; tot=0
for line in open(cnf):
    if line.startswith('p'): continue
    c=list(map(int,line.split()))[:-1]; tot+=1
    if not any((asg[abs(l)] if l>0 else not asg[abs(l)]) for l in c): bad+=1
print("facets",nf,"clauses",tot,"violated",bad)
