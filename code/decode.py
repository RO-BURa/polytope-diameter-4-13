import sys
from itertools import combinations
from collections import deque
n=int(sys.argv[1]); out=sys.argv[2]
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
facets=[T for T in combinations(range(n),4) if len({sg(T+(x,)) for x in range(n) if x not in T})==1]
fs=set(facets)
bad=[Tr for Tr in combinations(range(n),3) if sum(1 for T in facets if set(Tr)<=set(T)) not in (0,2)]
def bfs(s):
    d={s:0};q=deque([s])
    while q:
        X=q.popleft()
        for y in X:
            for x in range(n):
                if x in X: continue
                Y=tuple(sorted(set(X)-{y}|{x}))
                if Y in fs and Y not in d: d[Y]=d[X]+1; q.append(Y)
    return d
d=bfs((0,1,2,3))
print("facets",len(facets),"pm_bad",len(bad),"reached",len(d),"dist(F,G)",d.get((4,5,6,7)),"diam",max(max(bfs(X).values()) for X in facets))
