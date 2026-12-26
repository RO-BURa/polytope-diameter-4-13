# Notes (computation log)

Machine: 4-core cloud container, 15 GB RAM. Solvers built from source: kissat (GitHub HEAD,
Dec 2026), CaDiCaL 3.1.1, drat-trim `lrat-check` (GitHub HEAD).

## Prior-art check (2026-12-26)
* Bremner–Deza–Hua–Schewe (arXiv:0911.4982): Δ(4,12) = 7 via per-path chirotope SAT
  instances (MiniSat, SHARCNET); n = 13 not treated.
* Fischetti, Zenodo 25297397 / 25343075 / 25372005 (6–18 Dec 2026): unrefereed preprint
  (labelled AI-generated and unchecked by its author) claiming Δ(4,13) ≤ 9 and Δ(4,14) ≤ 10
  by a SAT relaxation over triangulated 3-spheres; states that Δ(4,13) ∈ {8, 9} is open.
* Epoch AI FrontierMath open problems: Hirsch conjecture in dimension 4 listed as open.

## Second prior-art search (2026-12-27)
Searched the web, arXiv, Zenodo listings and GitHub for an exact value of Δ(4,13):
* Fischetti's newest Zenodo version (record 25433011, same title as 25343075) appears in search
  results; its page could not be opened from here, but every readable version (25297397,
  25343075, 25372005 and the mirror page of the consolidated record) states only
  8 ≤ Δ(4,13) ≤ 9 and calls the exact value open.
* arXiv:2612.17067 (Consensus-Gated Lateral Prompting for Mathematical Discovery, Dec 2026)
  describes the same Δ(4,13) ≤ 9 computation, says d = 4 remains open, and calls 8 the best
  known lower bound.
* Wikipedia (Hirsch conjecture) and the Kim–Santos / Santos surveys give no value for n = 13.
* The November 2026 OpenAI preprint on the polynomial Hirsch conjecture is asymptotic and
  does not concern Δ(4,13).
No source claiming Δ(4,13) = 8 (or 9) was found.

## Development of the encoding (timings with kissat, one core)
| instance | expected | result | time |
|---|---|---|---|
| n=11, D=6, no symmetry breaking | SAT | SAT | seconds |
| n=11, D=7, no symmetry breaking | UNSAT | (killed after 25 min) | — |
| n=11, D=7, `--sym` | UNSAT | UNSAT | 492 s |
| n=11, D=7, `--sym --full --star` | UNSAT | UNSAT | 188 s |
| n=12, D=7, `--sym --full --star` | SAT | SAT (decoded: dist 7, realised by points) | 15 s |
| n=12, D=8, `--sym --full --star`, monolithic | UNSAT | (killed after 45 min) | — |
| n=12, D=8, 45 cubes | UNSAT | all 45 UNSAT | 1–108 s each |
| n=13, D=8, `--full --star`, no symmetry | SAT | SAT (dist 8; realised, see data/lb13_int.txt) | ~40 min |
| n=13, D=9, 57 cubes (CaDiCaL, LRAT) | ? | all UNSAT, all 57 LRAT proofs verified | 4 s – 7,944 s; total 37,057 s |
| n=13, D=9, kissat cross-check | ? | 45 of 57 cubes run, all UNSAT | up to ~33 min |

## Lower-bound example
The n=13, D=8 model was turned into points by `realize.py` (gradient search on the
facet-orientation inequalities), improved by `polish.py` (random search maximising the
minimum normalised margin), rounded to integers with |x| ≤ 100 and checked exactly by
`verify_lb.py`, which recomputes the hull from the points alone.

## Soundness remarks
* Spurious `true` values of reach variables only make the formula harder to satisfy, so the
  one-directional reach clauses are sound for UNSAT conclusions.
* Lex-leader constraints are imposed only for group elements that fix the cube; any subset
  of such constraints is satisfied by the lexicographically smallest solution in the orbit.
  The reflection symmetry (global sign of the chirotope) does not change facets or cubes.
* Cube cover: `cubes.py` checks that the orbit sizes add up to 5^8 = 390,625.

## Remarks on difficulty
* Cubes with many distinct neighbour vertices and small stabilisers are the hardest
  (cubes 41 and 42 took about 2 h each; most cubes take seconds to 15 minutes).
* A second-level split of cube 42 (two more ridges, 81 subcases) was tried and abandoned:
  single subcases took over 20 minutes, slower than the undivided cube.
* Monolithic CNFs without the neighbour split are much slower (n=12, D=8 did not finish in
  45 minutes, while its 45 cubes took 1,966 s in total).
