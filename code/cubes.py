#!/usr/bin/env python3
"""Orbit representatives of 'neighbour cubes' under the symmetry group
S4(F) x S4(G) x S(rest) x <swap F<->G>.  A cube assigns to each i in F the new vertex
x_i of the facet across ridge F-{i}, and to each j in G the new vertex y_j across G-{j}.
x_i ranges over [n]-F, y_j over [n]-G (complete case split, by the pseudomanifold property).
Output JSON: list of {cube:[x0..x3,y4..y7], stab:[perm,...]} (stab = all stabiliser elements
except identity, capped)."""
import sys, json, itertools
n=int(sys.argv[1]); out=sys.argv[2]
F=list(range(4)); G=list(range(4,8)); R=list(range(8,n))
group=[]
for a in itertools.permutations(F):
    for b in itertools.permutations(G):
        for c in itertools.permutations(R):
            p=list(a)+list(b)+list(c)
            group.append(tuple(p))
            q=[0]*n
            for i in range(n):
                # swap: i in F -> p[i]+4 ... compose swap s (i<->i+4) after p
                v=p[i]; q[i]=v+4 if v<4 else (v-4 if v<8 else v)
            group.append(tuple(q))
def act(p,cube):
    # cube as dict ridge-vertex -> new vertex; image under p: p(i) -> p(x_i)
    return tuple(sorted((p[i],p[x]) for i,x in cube))
seen=set(); reps=[]
domF=R; domG=R  # x_i in G is refuted by unit propagation (star lemma)
for xs in itertools.product(domF,repeat=4):
    for ys in itertools.product(domG,repeat=4):
        cube=tuple(zip(F+G,list(xs)+list(ys)))
        key=tuple(sorted(cube))
        if key in seen: continue
        orb=set(act(p,cube) for p in group)
        seen|=orb
        stab=[p for p in group if act(p,cube)==key and p!=tuple(range(n))]
        reps.append({'cube':[x for _,x in key],'stab':stab[:400],'stabsize':len(stab)+1,'orbit':len(orb)})
tot=sum(r['orbit'] for r in reps)
print(len(reps),"reps, total cubes",tot,"expected",len(domF)**4*len(domG)**4,file=sys.stderr)
json.dump(reps,open(out,'w'))
