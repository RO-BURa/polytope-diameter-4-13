# Δ(4,13) = 8: the maximum diameter of 4-polytopes with 13 facets

**Result.** Every 4-dimensional convex polytope with 13 facets has a graph of diameter at
most 8, and some 4-polytope with 13 facets has diameter exactly 8. Hence

    Δ(4,13) = 8.

Before this computation the value was open: Kim–Santos and the Santos survey list n = 13 as
open, and an unrefereed December 2026 Zenodo preprint by M. Fischetti claims the Hirsch bound
Δ(4,13) ≤ 9 and states 8 ≤ Δ(4,13) ≤ 9. Here both bounds are certified independently. A second search on 2026-12-27 found no source
that determines the exact value (details in `NOTES.md`). The Hirsch bound n − d = 9 is therefore not
attained; in dimension 4 it is now known to fail to be sharp for n = 10, 11, 12, 13.

The upper bound is a computer proof (SAT + checked LRAT certificates). The lower bound is an
explicit polytope with integer coordinates, checked with exact arithmetic.

## Lower bound: an explicit polytope

`data/lb13_int.txt` lists 13 integer points in R^4 (|coordinate| ≤ 100). Their convex hull P
is a simplicial 4-polytope with 13 vertices and 45 facets. Its polar P* is a simple
4-polytope with 13 facets and 45 vertices whose graph has diameter 8.

    python3 code/verify_lb.py data/lb13_int.txt

checks with exact integer arithmetic (Bareiss determinants) that the points are in general
position, all 13 are vertices, the facets form a closed pseudomanifold, and the
facet-adjacency graph (= graph of P*) has diameter 8. Output:

    points=13 facets=45 general_position=yes all_vertices=yes pseudomanifold=yes
    diameter of polar simple polytope = 8, attained between facets ((0, 1, 2, 3), (4, 5, 6, 7))

## Upper bound: no 4-polytope with 13 facets has diameter 9

Standard reductions:
1. Δ(d,n) is attained by a simple polytope (Klee). Pass to the polar: a simplicial 4-polytope
   with 13 vertices; after a small perturbation the vertices are in general position, so
   the signs of the 5×5 determinants det[1 p_B] form a uniform rank-5 chirotope.
2. If two vertices of the simple polytope lie on a common facet, their distance is at most
   Δ(3,12) = 7 (Klee: Δ(3,m) = ⌊2m/3⌋ − 1). So a pair at distance ≥ 9 has disjoint facet
   sets: in the polar, two disjoint facets F = {0,1,2,3}, G = {4,5,6,7}.

CNF (`code/enc.py`, options `--pm --allv --full --star`):
* 1287 chirotope variables, all 3-term Grassmann–Plücker relations (uniform case);
* facet variables for all 715 four-sets (facet ⇔ all other points strictly on one side);
* every triangle lies in 0 or 2 facets; every point lies in a facet;
* BFS distance layers 0..8 from F and from G, with meet constraints forbidding dist(F,G) ≤ 8;
* star lemmas valid for real polytopes: two facets sharing exactly one vertex are within
  distance Δ(3,12) = 7 (the vertex figure is a 3-polytope with ≤ 12 facets); two facets
  sharing exactly an edge are within distance 5 (the edge link is a cycle of length ≤ 11).

Case split and symmetry (`code/cubes.py`): across each ridge F − {i} there is exactly one
other facet F − {i} + {x_i}; likewise y_j for G. A neighbour of F containing a vertex of G
is impossible (distance ≤ 1 + 7 = 8); these 32 cases are refuted separately
(`code/check_gside.sh`, 32 LRAT-checked refutations). The remaining 5^8 = 390,625 choices of
(x_0..x_3, y_4..y_7) ∈ {8..12}^8 fall into 57 orbits under S4(F) × S4(G) × S5(rest) × (F↔G).
Each orbit representative becomes one CNF with the 8 neighbour facets fixed and lex-leader
constraints on the facet vector for elements of its stabiliser (a sound partial symmetry
break: the lexicographically smallest member of each orbit satisfies them).

All 57 CNFs are unsatisfiable. Each was solved by CaDiCaL 3.1.1 with an LRAT proof, and every
proof was checked by `lrat-check` (drat-trim repository); proofs were deleted after checking.
Total solve time 37,057 s (about 10.3 CPU hours on one 4-core machine); the hardest cube took
7,944 s; the 57 LRAT proofs total 17.0 GB.
The SHA-256 of each CNF, solve time, proof size and check result are in `CHECK.txt`. The CNFs
were also solved by kissat (independent solver, no proof) for 45 of the 57 cubes, all UNSAT.

## Validation of the encoding

* `code/test_real.py`: the chirotope/facet/pseudomanifold clauses are satisfied by the true
  signs of random point sets in R^4 (no violated clause).
* Known values are reproduced: Δ(4,11) ≤ 6 (monolithic, UNSAT) and Δ(4,12) ≤ 7 (45 cubes,
  all UNSAT with checked LRAT proofs, 1,966 s in total; listed in CHECK.txt), while distance 7 for n = 12 and distance 8 for n = 13 are satisfiable and the
  models were realised by actual points (the n = 13 model is the lower-bound example).

## Reproduce

Needs Python 3 (numpy only for realize/polish), CaDiCaL (`--lrat`), kissat (optional),
`lrat-check` from https://github.com/marijnheule/drat-trim.

    python3 code/cubes.py 13 data/cubes13.json        # 57 orbit representatives
    for i in $(seq 0 56); do CADICAL=cadical LRATCHECK=lrat-check \
        sh code/prove.sh 13 9 data/cubes13.json $i out; done   # writes out/proofs.txt
    sh code/check_gside.sh 13 9 out                    # the 32 excluded cases
    python3 code/verify_lb.py data/lb13_int.txt         # lower bound

Total CPU time for the 57 cubes: about 10.3 hours (per-cube times in CHECK.txt).

## Trust base

The encoder `enc.py` and the case-split argument (`cubes.py`, symmetry reasoning above), the
cited theorems (Klee: simple polytopes attain Δ; Δ(3,m) = ⌊2m/3⌋ − 1), and `lrat-check`.
This is a computational result that has not been peer reviewed.

AI Assistant was used for the computation and for writing this document.

## References
* D. Bremner, A. Deza, W. Hua, L. Schewe, More bounds on the diameters of convex polytopes,
  Optim. Methods Softw. 28 (2013); arXiv:0911.4982 (Δ(4,12) = 7).
* D. Bremner, L. Schewe, Edge-graph diameter bounds for convex polytopes with few facets,
  Experiment. Math. 20 (2011); arXiv:0809.0915.
* E. D. Kim, F. Santos, An update on the Hirsch conjecture, arXiv:0907.1186.
* M. Fischetti, Zenodo records 25297397, 25343075, 25372005 (Dec 2026; unrefereed,
  Δ(4,13) ≤ 9 and Δ(4,14) ≤ 10).
