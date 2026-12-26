#!/usr/bin/env python3
"""Exact, self-contained check of a lower-bound example.
Input: n integer points in R^4 (one per line).  Computes, with exact integer arithmetic,
the facets of their convex hull (4-subsets with all other points strictly on one side),
checks general position (every 5-subset affinely independent => hull is simplicial and every
point is a vertex), and the diameter of the facet-adjacency graph, which equals the graph
diameter of the polar simple 4-polytope with n facets."""
import sys
from itertools import combinations
from collections import deque
pts=[tuple(map(int,l.split())) for l in open(sys.argv[1]) if l.strip()]
n=len(pts); assert all(len(p)==4 for p in pts)
def det(M):
    # exact integer determinant (Bareiss)
    M=[r[:] for r in M]; m=len(M); sign=1; prev=1
    for k in range(m-1):
        if M[k][k]==0:
            for r in range(k+1,m):
                if M[r][k]!=0: M[k],M[r]=M[r],M[k]; sign=-sign; break
            else: return 0
        for i in range(k+1,m):
            for j in range(k+1,m):
                M[i][j]=(M[i][j]*M[k][k]-M[i][k]*M[k][j])//prev
        prev=M[k][k]
    return sign*M[m-1][m-1]
def D(idx): return det([[1]+list(pts[i]) for i in idx])
dets={B:D(B) for B in combinations(range(n),5)}
assert all(v!=0 for v in dets.values()), "not in general position"
def sgn(T,x):
    t=list(T)+[x]; s=1
    for i in range(5):
        for j in range(i+1,5):
            if t[i]>t[j]: s=-s
    return s*(1 if dets[tuple(sorted(t))]>0 else -1)
facets=[T for T in combinations(range(n),4) if len({sgn(T,x) for x in range(n) if x not in T})==1]
fs=set(facets)
assert all(any(v in T for T in facets) for v in range(n)), "some point not a vertex"
for Tr in combinations(range(n),3):
    c=sum(1 for T in facets if set(Tr)<=set(T)); assert c in (0,2)
def bfs(s):
    d={s:0}; q=deque([s])
    while q:
        X=q.popleft()
        for y in X:
            for x in range(n):
                if x in X: continue
                Y=tuple(sorted(set(X)-{y}|{x}))
                if Y in fs and Y not in d: d[Y]=d[X]+1; q.append(Y)
    return d
diam=0; arg=None
for X in facets:
    d=bfs(X); assert len(d)==len(facets)
    m=max(d.values())
    if m>diam: diam=m; arg=(X,max(d,key=d.get))
print(f"points={n} facets={len(facets)} general_position=yes all_vertices=yes pseudomanifold=yes")
print(f"diameter of polar simple polytope = {diam}, attained between facets {arg}")
