#!/bin/sh
# Cubes where a neighbour of F uses a vertex of G (or a neighbour of G uses a vertex of F)
# are excluded from cubes.py. This script shows each such case is refuted outright:
# base CNF (no symmetry breaking, no cube) + unit f(T) for T = F-i+g, solved with LRAT + check.
n=${1:-13}; D=${2:-9}; O=${3:-gside}
mkdir -p $O; B=/tmp/gs_base.cnf
python3 "$(dirname "$0")"/enc.py $n $D $B --pm --allv --full --star 2>/dev/null
python3 - "$n" "$B" <<'PY' > /tmp/gs_list.txt
import sys
from itertools import combinations
n=int(sys.argv[1])
quads=list(combinations(range(n),4)); base=len(list(combinations(range(n),5)))
f={T:base+1+i for i,T in enumerate(quads)}
F={0,1,2,3}; G={4,5,6,7}
for i in F:
    for g in G: print(f[tuple(sorted(F-{i}|{g}))], "F", i, g)
for j in G:
    for x in F: print(f[tuple(sorted(G-{j}|{x}))], "G", j, x)
PY
while read v side a b; do
  C=/tmp/gs_$v.cnf
  awk -v v=$v 'NR==1{split($0,h," "); print h[1],h[2],h[3],h[4]+1; print v" 0"; next} {print}' $B > $C
  ${CADICAL:-cadical} -q --lrat --binary=false $C /tmp/gs_$v.lrat >/dev/null 2>&1; rc=$?
  ok=$(${LRATCHECK:-lrat-check} $C /tmp/gs_$v.lrat | grep -c "^c VERIFIED")
  echo "case $side ridge-without $a new-vertex $b : var $v rc=$rc lrat_verified=$ok" >> $O/gside.txt
  rm -f $C /tmp/gs_$v.lrat
done < /tmp/gs_list.txt
rm -f $B
