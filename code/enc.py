#!/usr/bin/env python3
"""CNF encoding: is there a simplicial 4-polytope with n vertices (general position) whose
facet-adjacency graph has two vertex-disjoint facets F={0,1,2,3}, G={4,5,6,7} at distance >= D?
(Polar view of a simple 4-polytope with n facets and two vertices at distance >= D with
disjoint facet sets.)  UNSAT => no such polytope.

Variables: chi(B) for every 5-subset B (sign of det[1 p_B]: uniform rank-5 chirotope),
f(T) for every 4-subset T (T is a facet), BFS reach-layer variables.
Always: 3-term Grassmann-Pluecker relations (uniform case), facet definition (all other points
strictly on one side of T), f(F), f(G), and chi(0,1,2,3,4)=+ (reflection symmetry).
Options:
  --pm     every triangle lies in 0 or 2 facets
  --allv   every point lies in some facet (all points are vertices)
  --full   BFS layers 0..D-1 from F and from G, meet constraints forbid dist(F,G) <= D-1
  --star   facets sharing exactly one vertex are within Delta(3,n-1) = floor(2(n-1)/3)-1
           (vertex figure = 3-polytope with <= n-1 facets, Klee); facets sharing exactly an
           edge are within floor((n-2)/2) (edge link = cycle of length <= n-2)
  --sym    lex-leader constraints on the f-vector for adjacent transpositions inside the blocks
           F, G, rest, plus the F<->G swap
  --sym2   with --sym: all transpositions inside the blocks
  cube=FILE:IDX  orbit representative IDX from cubes.py: unit facets for the 8 neighbour facets
           of F and G, and lex-leader constraints for the cube's stabiliser elements (these
           replace the global --sym generators)
  extra=a-b-c-d,...  additional asserted facets (second-level split, prove2.sh)
  --nodist only the chirotope/facet part (used by test_real.py)
Usage: enc.py n D out.cnf [options]
"""
import sys, itertools
from itertools import combinations
n=int(sys.argv[1]); D=int(sys.argv[2]); out=sys.argv[3]
opts=set(a for a in sys.argv[4:] if not a.startswith('cube=') and not a.startswith('extra='))
EXTRA=[tuple(sorted(map(int,q.split('-')))) for a in sys.argv[4:] if a.startswith('extra=') for q in a[6:].split(',') if q]
CUBE=None
for a in sys.argv[4:]:
    if a.startswith('cube='):
        import json; fn,idx=a[5:].split(':'); CUBE=json.load(open(fn))[int(idx)]
R=5
nv=0
def new():
    global nv; nv+=1; return nv
chi={B:new() for B in combinations(range(n),R)}
def perm_sign(t):
    s=1; t=list(t)
    for i in range(len(t)):
        for j in range(i+1,len(t)):
            if t[i]>t[j]: s=-s
    return s
def lit(t):  # literal for chi(ordered tuple t), all distinct
    return chi[tuple(sorted(t))]*perm_sign(t)
cl=[]
# 3-term Grassmann-Pluecker (uniform): the three signed terms are not all equal
for S in combinations(range(n),R-2):
    rest=[x for x in range(n) if x not in S]
    for a,b,c,d in combinations(rest,4):
        terms=[(lit(S+(a,b)),lit(S+(c,d)),1),(lit(S+(a,c)),lit(S+(b,d)),-1),(lit(S+(a,d)),lit(S+(b,c)),1)]
        # term value (+1/-1) = s * x * y where x,y = +1 if literal true.  boolean: x true -> +1
        for target in (1,-1):
            # forbid all terms == target
            choices=[]
            for (x,y,s) in terms:
                opts2=[]
                for vx in (1,-1):
                    for vy in (1,-1):
                        if s*vx*vy==target: opts2.append((vx,vy))
                choices.append([(x,y,vx,vy) for vx,vy in opts2])
            for combo in itertools.product(*choices):
                c=[]
                for (x,y,vx,vy) in combo:
                    # literal x has value vx: forbid -> add negation
                    c.append(-x if vx==1 else x)
                    c.append(-y if vy==1 else y)
                cl.append(c)
# facets
quads=list(combinations(range(n),4))
f={}
for T in quads:
    v=new(); f[T]=v
    s=[lit(T+(x,)) for x in range(n) if x not in T]
    for i in range(len(s)-1):
        cl.append([-v,-s[i],s[i+1]]); cl.append([-v,s[i],-s[i+1]])
    cl.append([v]+[-x for x in s]); cl.append([v]+s)
F=tuple(range(4)); G=tuple(range(4,8))
if '--nodist' not in opts:
    cl.append([f[F]]); cl.append([f[G]])
    cl.append([chi[tuple(range(5))]])  # global sign
if '--pm' in opts:  # each triangle in 0 or 2 facets (valid for polytopes)
    for Tr in combinations(range(n),3):
        fs=[f[tuple(sorted(Tr+(x,)))] for x in range(n) if x not in Tr]
        # not exactly 1, at most 2
        for i,a in enumerate(fs):
            cl.append([-a]+[b for j,b in enumerate(fs) if j!=i])
        for a,b,c in combinations(fs,3): cl.append([-a,-b,-c])
if '--allv' in opts:
    for v in range(n):
        cl.append([f[T] for T in quads if v in T])

if '--sym' in opts and '--nodist' not in opts:
    def lexle(sigma):
        # f <=lex f o sigma over quads in lexicographic order; only moved quads matter
        pairs=[]
        for T in quads:
            U=tuple(sorted(sigma[x] for x in T))
            if U!=T: pairs.append((f[T],f[U]))
        # x <=lex y : standard chain encoding with eq-prefix vars
        prev=None
        for (x,y) in pairs:
            # if prefix equal (prev true or first) then x<=y i.e. not(x and not y)
            if prev is None: cl.append([-x,y])
            else: cl.append([-prev,-x,y])
            e=new()  # e -> prefix equal including this position
            if prev is None: cl.append([e,-x,-y]); cl.append([e,x,y])
            else: cl.append([-prev,e,-x,-y]); cl.append([-prev,e,x,y])
            # e true allowed only if consistent? (only implications needed: prefix-eq forced true when equal)
            prev=e
    gens=[]
    def tr(i,j):
        p=list(range(n)); p[i],p[j]=p[j],p[i]; return p
    blocks=[range(0,4),range(4,8),range(8,n)]
    for bl in blocks:
        bl=list(bl)
        if '--sym2' in opts:
            for i,j in combinations(bl,2): gens.append(tr(i,j))
        else:
            for i in range(len(bl)-1): gens.append(tr(bl[i],bl[i+1]))
    if (D-1)%2==0:
        p=list(range(n))
        for i in range(4): p[i],p[i+4]=i+4,i
        gens.append(p)
    if CUBE is not None:
        gens=[tuple(p) for p in CUBE['stab']]
    for g in gens: lexle(g)
for Q in EXTRA:  # additional asserted facets (second-level case split)
    cl.append([f[Q]])
if CUBE is not None:
    c=CUBE['cube']
    for i in range(4):
        cl.append([f[tuple(sorted(set(F)-{i}|{c[i]}))]])
    for j in range(4):
        cl.append([f[tuple(sorted(set(G)-{4+j}|{c[4+j]}))]])

# reach layers
nb={T:[tuple(sorted(set(T)-{y}|{x})) for y in T for x in range(n) if x not in T] for T in quads}
def layers(start,K):
    r=[{T:new() for T in quads} for _ in range(K+1)]
    cl.append([r[0][start]])
    for k in range(K+1):
        for T in quads:
            cl.append([-r[k][T],f[T]])
            if k>0:
                cl.append([-r[k-1][T],r[k][T]])
                for Y in nb[T]:
                    cl.append([-r[k-1][Y],-f[T],r[k][T]])
    return r[K]
def layers_full(start,K):
    r=[{T:new() for T in quads} for _ in range(K+1)]
    cl.append([r[0][start]])
    for k in range(K+1):
        for T in quads:
            cl.append([-r[k][T],f[T]])
            if k>0:
                cl.append([-r[k-1][T],r[k][T]])
                for Y in nb[T]:
                    cl.append([-r[k-1][Y],-f[T],r[k][T]])
    return r
def D3(m): return (2*m)//3-1
if '--nodist' not in opts and '--full' not in opts:
    a=(D-1+1)//2; b=(D-1)//2
    rF=layers(F,a); rG=layers(G,b)
    for T in quads: cl.append([-rF[T],-rG[T]])
if '--full' in opts:
    L=D-1
    rF=layers_full(F,L); rG=layers_full(G,L)
    for k in range(L+1):
        for T in quads: cl.append([-rF[k][T],-rG[L-k][T]])
    if '--star' in opts:
        dv=D3(n-1); de=(n-2)//2
        for r in (rF,rG):
            for X in quads:
                sX=set(X)
                for Y in quads:
                    c=len(sX&set(Y))
                    if c==1: dd=dv
                    elif c==2: dd=de
                    else: continue
                    for k in range(L+1-dd):
                        cl.append([-r[k][X],-f[Y],r[k+dd][Y]])
with open(out,'w') as fh:
    fh.write(f"p cnf {nv} {len(cl)}\n")
    for c in cl: fh.write(" ".join(map(str,c))+" 0\n")
print(f"n={n} D={D} vars={nv} clauses={len(cl)} chi_vars={len(chi)}",file=sys.stderr)
